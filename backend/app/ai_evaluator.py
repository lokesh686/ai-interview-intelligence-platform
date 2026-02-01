from typing import Dict, Any, List
import os
from openai import OpenAI
from dotenv import load_dotenv
from .schemas import EvaluationResult

# Try to import RAG engine (optional dependency)
try:
    from .rag_engine import rag_engine
    RAG_AVAILABLE = True
except ImportError:
    RAG_AVAILABLE = False
    rag_engine = None

load_dotenv()


class AIEvaluator:
    """AI-powered interview evaluator using OpenAI GPT"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")
    
    def generate_question(
        self,
        position: str,
        difficulty: str,
        question_type: str,
        previous_questions: List[str] = None
    ) -> str:
        """
        Generate an interview question using senior interviewer persona
        
        Args:
            position: Job position
            difficulty: easy, medium, or hard
            question_type: technical, behavioral, or coding (maps to DSA/Behavioral)
            previous_questions: List of already asked questions to avoid repetition
            
        Returns:
            Generated question text
        """
        previous_context = ""
        if previous_questions:
            previous_context = f"\n\nAvoid asking similar questions to these:\n" + "\n".join(
                f"- {q}" for q in previous_questions[-3:]
            )
        
        # Map question_type to interview type
        interview_type = "DSA" if question_type in ["technical", "coding"] else "Behavioral"
        
        prompt = f"""You are a senior interviewer at a top product-based tech company.

Generate ONE interview question for the role: {position}
Interview type: {interview_type}
Difficulty: {difficulty.capitalize()}

Rules:
- Question must test real-world problem solving
- Avoid trivia
- Clearly state constraints
- Do NOT give the answer
{previous_context}

Return output as JSON:
{{
  "question": "...",
  "expected_skills": ["..."],
  "difficulty_reason": "..."
}}"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system", 
                    "content": "You are a senior interviewer at a top product-based tech company. Generate high-quality, real-world interview questions."
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            max_tokens=400,
            response_format={"type": "json_object"}
        )
        
        import json
        result = json.loads(response.choices[0].message.content)
        
        # Return just the question text for backward compatibility
        # Store the full result if needed for future enhancements
        return result.get("question", response.choices[0].message.content.strip())
    
    def evaluate_with_rubric(
        self,
        question: str,
        answer: str,
        position: str,
        question_type: str
    ) -> Dict[str, Any]:
        """
        Evaluate answer using official interview rubrics with strict scoring
        
        Args:
            question: The interview question
            answer: User's answer
            position: Job position
            question_type: Type of question
            
        Returns:
            Rubric-based evaluation with category scores and justification
        """
        # Get rubric context and ideal answer from RAG
        rubric_query = f"Interview rubric for {question_type} questions for {position}"
        rubric_context = rag_engine.retrieve_context(rubric_query, k=2)
        rubric_text = "\n".join(rubric_context) if rubric_context else "Standard technical interview rubric"
        
        ideal_answer_query = f"{position} {question_type}: {question}"
        ideal_answer_context = rag_engine.retrieve_context(ideal_answer_query, k=2)
        ideal_answer_text = "\n".join(ideal_answer_context) if ideal_answer_context else "No ideal answer available"
        
        prompt = f"""You are evaluating a candidate using official interview rubrics.

Interview Rubric (retrieved from vector DB):
{rubric_text}

Ideal Answer Summary (retrieved):
{ideal_answer_text}

Question:
{question}

Candidate Answer:
{answer}

Evaluation Rules:
- Be strict but fair
- Justify every score
- Penalize shallow understanding
- Reward depth, clarity, and completeness
- Consider the position level: {position}

Score each category from 0–10:
- problem_understanding: Does candidate grasp the core problem?
- approach_correctness: Is the approach/solution correct and optimal?
- edge_cases: Did they consider edge cases and constraints?
- communication: How clearly did they explain their thinking?

Return JSON ONLY:
{{
  "scores": {{
    "problem_understanding": 0,
    "approach_correctness": 0,
    "edge_cases": 0,
    "communication": 0
  }},
  "overall_score": 0,
  "justification": "..."
}}"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a strict but fair technical interviewer using official rubrics. Be rigorous in your evaluation."
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,  # Lower temperature for more consistent scoring
            max_tokens=800,
            response_format={"type": "json_object"}
        )
        
        import json
        result = json.loads(response.choices[0].message.content)
        
        # Ensure overall_score is calculated if not provided
        if "overall_score" not in result or result["overall_score"] == 0:
            scores = result.get("scores", {})
            if scores:
                result["overall_score"] = round(sum(scores.values()) / len(scores), 1)
        
        return result
    
    def decompose_answer(
        self,
        question: str,
        answer: str
    ) -> Dict[str, Any]:
        """
        Decompose candidate's answer into structured analytical dimensions
        
        Args:
            question: The interview question
            answer: User's answer
            
        Returns:
            Structured decomposition of the answer
        """
        prompt = f"""You are an expert technical interviewer.

Analyze the candidate's answer below and decompose it into structured components.

Question:
{question}

Candidate Answer:
{answer}

Decompose into the following dimensions:
- Conceptual Understanding
- Logical Structure
- Technical Depth
- Communication Clarity
- Red Flags (if any)

Return STRICT JSON:
{{
  "conceptual_understanding": "...",
  "logical_structure": "...",
  "technical_depth": "...",
  "communication_clarity": "...",
  "red_flags": ["..."]
}}"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert technical interviewer analyzing candidate responses with precision."
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=600,
            response_format={"type": "json_object"}
        )
        
        import json
        return json.loads(response.choices[0].message.content)
    
    def evaluate_answer(
        self,
        question: str,
        answer: str,
        position: str,
        question_type: str,
        use_rubric: bool = True
    ) -> Dict[str, Any]:
        """
        Evaluate an interview answer using AI with structured decomposition and optional rubric scoring
        
        Args:
            question: The interview question
            answer: User's answer
            position: Job position
            question_type: Type of question
            use_rubric: Whether to include rubric-based scoring (default: True)
            
        Returns:
            Evaluation result with score, feedback, decomposition, and optional rubric scores
        """
        # Stage 1: Decompose answer into structured analysis
        decomposition = self.decompose_answer(question, answer)
        
        # Stage 2: Retrieve relevant context using RAG (if available)
        rag_context = {}
        if RAG_AVAILABLE and rag_engine:
            try:
                rag_context = rag_engine.get_enhanced_context(position, question, answer)
            except Exception as e:
                # RAG failed, continue without it
                rag_context = {"error": str(e)}
        
        # Stage 3: Rubric-based scoring (if requested)
        rubric_eval = {}
        if use_rubric:
            rubric_eval = self.evaluate_with_rubric(
                question, answer, position, question_type
            )
        
        # Build decomposition context for evaluation
        decomp_context = f"""
Answer Decomposition Analysis:
- Conceptual Understanding: {decomposition.get('conceptual_understanding', 'N/A')}
- Logical Structure: {decomposition.get('logical_structure', 'N/A')}
- Technical Depth: {decomposition.get('technical_depth', 'N/A')}
- Communication Clarity: {decomposition.get('communication_clarity', 'N/A')}
- Red Flags: {', '.join(decomposition.get('red_flags', [])) if decomposition.get('red_flags') else 'None'}
"""
        
        # Build rubric context if available
        rubric_context = ""
        if rubric_eval:
            rubric_context = f"""
Rubric-Based Scores:
- Problem Understanding: {rubric_eval['scores']['problem_understanding']}/10
- Approach Correctness: {rubric_eval['scores']['approach_correctness']}/10
- Edge Cases: {rubric_eval['scores']['edge_cases']}/10
- Communication: {rubric_eval['scores']['communication']}/10
- Rubric Overall Score: {rubric_eval['overall_score']}/10
- Rubric Justification: {rubric_eval['justification']}
"""
        
        prompt = f"""Evaluate this interview answer for a {position} position.

Question Type: {question_type}
Question: {question}

Candidate's Answer: {answer}

{decomp_context}

{rubric_context}

{rag_context}

Based on the decomposition analysis and rubric scores above, provide a comprehensive evaluation with:
1. Score (0-10) - weighted by the decomposition dimensions and rubric scores
2. Overall feedback incorporating the decomposition insights and rubric justification
3. Key strengths (list 2-3 points)
4. Areas for improvement (list 2-3 points)
5. Whether a follow-up question is recommended (true/false)

Evaluation Criteria:
- Clarity and structure
- Technical accuracy (for technical questions)
- Depth of knowledge
- Communication skills
- Problem-solving approach
- Relevance to the question

Format your response as JSON with these exact keys:
{{
    "score": <number 0-10>,
    "feedback": "<detailed feedback>",
    "strengths": ["<strength 1>", "<strength 2>", ...],
    "improvements": ["<improvement 1>", "<improvement 2>", ...],
    "follow_up_suggested": <true/false>,
    "decomposition": {{
        "conceptual_understanding": "...",
        "logical_structure": "...",
        "technical_depth": "...",
        "communication_clarity": "...",
        "red_flags": ["..."]
    }},
    "rubric_scores": {{
        "problem_understanding": 0,
        "approach_correctness": 0,
        "edge_cases": 0,
        "communication": 0
    }}
}}"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert technical interviewer. Provide fair, constructive, and detailed evaluations based on structured analysis and rubric scoring."
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1200,
            response_format={"type": "json_object"}
        )
        
        import json
        result = json.loads(response.choices[0].message.content)
        
        # Ensure decomposition is included in the result
        if "decomposition" not in result:
            result["decomposition"] = decomposition
        
        # Ensure rubric scores are included if rubric evaluation was done
        if rubric_eval and "rubric_scores" not in result:
            result["rubric_scores"] = rubric_eval["scores"]
        
        return result
    
    def generate_overall_feedback(
        self,
        position: str,
        questions_and_evaluations: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generate overall interview feedback
        
        Args:
            position: Job position
            questions_and_evaluations: List of Q&A with evaluations
            
        Returns:
            Overall score and comprehensive feedback
        """
        qa_summary = "\n\n".join([
            f"Q: {qa['question']}\nA: {qa['answer']}\nScore: {qa['evaluation']['score']}/10"
            for qa in questions_and_evaluations
        ])
        
        prompt = f"""Provide overall interview feedback for a {position} candidate.

Interview Summary:
{qa_summary}

Generate:
1. Overall score (average with context-aware adjustment)
2. Comprehensive feedback covering:
   - Overall performance
   - Key strengths across all answers
   - Main areas for improvement
   - Hiring recommendation (Strong Yes, Yes, Maybe, No)
   - Specific advice for the candidate

Format as JSON:
{{
    "overall_score": <number 0-10>,
    "feedback": "<comprehensive feedback>",
    "recommendation": "<Strong Yes|Yes|Maybe|No>",
    "key_takeaways": ["<point 1>", "<point 2>", ...]
}}"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a senior technical interviewer providing final candidate assessment."
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1000,
            response_format={"type": "json_object"}
        )
        
        import json
        return json.loads(response.choices[0].message.content)
    
    def analyze_performance(
        self,
        past_evaluations: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analyze candidate performance across multiple interview evaluations
        to identify patterns, weaknesses, and root causes
        
        Args:
            past_evaluations: List of evaluation dictionaries with scores, feedback, etc.
            
        Returns:
            Analysis with failure patterns, root causes, and confidence level
        """
        if not past_evaluations:
            return {
                "failure_patterns": [],
                "root_causes": [],
                "confidence_level": "Low",
                "message": "No evaluations provided for analysis",
                "total_evaluations": 0,
                "average_score": 0
            }
        
        # Format evaluations for analysis
        evaluations_text = ""
        for idx, eval_data in enumerate(past_evaluations, 1):
            evaluations_text += f"\n--- Evaluation {idx} ---\n"
            evaluations_text += f"Score: {eval_data.get('score', 'N/A')}/10\n"
            evaluations_text += f"Feedback: {eval_data.get('feedback', 'N/A')}\n"
            
            if 'improvements' in eval_data:
                evaluations_text += f"Areas for Improvement: {', '.join(eval_data['improvements'])}\n"
            
            if 'rubric_scores' in eval_data:
                rubric = eval_data['rubric_scores']
                evaluations_text += f"Rubric Scores: Problem Understanding={rubric.get('problem_understanding', 'N/A')}, "
                evaluations_text += f"Approach={rubric.get('approach_correctness', 'N/A')}, "
                evaluations_text += f"Edge Cases={rubric.get('edge_cases', 'N/A')}, "
                evaluations_text += f"Communication={rubric.get('communication', 'N/A')}\n"
            
            if 'decomposition' in eval_data:
                decomp = eval_data['decomposition']
                if decomp.get('red_flags'):
                    evaluations_text += f"Red Flags: {', '.join(decomp['red_flags'])}\n"
        
        prompt = f"""You are an interview performance analyst.

Below are multiple interview evaluations for the same candidate:
{evaluations_text}

Tasks:
1. Identify repeated weaknesses (patterns that appear in 2+ evaluations)
2. Classify failure patterns (e.g., "consistently weak on edge cases", "struggles with system design", "poor communication")
3. Determine root causes (underlying issues causing the patterns)
4. Assess confidence level based on:
   - Low: < 3 evaluations or inconsistent patterns
   - Medium: 3-5 evaluations with some patterns
   - High: 6+ evaluations with clear, consistent patterns

Return JSON ONLY:
{{
  "failure_patterns": ["pattern 1", "pattern 2", ...],
  "root_causes": ["root cause 1", "root cause 2", ...],
  "confidence_level": "Low | Medium | High",
  "recommendations": ["actionable recommendation 1", "actionable recommendation 2", ...]
}}"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert interview performance analyst. Identify patterns and root causes with precision."
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=800,
            response_format={"type": "json_object"}
        )
        
        import json
        result = json.loads(response.choices[0].message.content)
        
        # Add metadata
        result["total_evaluations"] = len(past_evaluations)
        result["average_score"] = round(
            sum(e.get('score', 0) for e in past_evaluations) / len(past_evaluations), 1
        ) if past_evaluations else 0
        
        return result


# Global evaluator instance
ai_evaluator = AIEvaluator()
