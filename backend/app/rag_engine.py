from typing import List, Dict, Any
import os
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.docstore.document import Document
from dotenv import load_dotenv

load_dotenv()


class RAGEngine:
    """Retrieval-Augmented Generation engine for context-aware interview evaluation"""
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        self.persist_directory = persist_directory
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        
        # Initialize or load vector store
        try:
            self.vectorstore = Chroma(
                persist_directory=persist_directory,
                embedding_function=self.embeddings
            )
        except:
            self.vectorstore = None
    
    def add_documents(self, documents: List[Dict[str, Any]]) -> None:
        """
        Add documents to the knowledge base
        
        Args:
            documents: List of dicts with 'content' and optional 'metadata'
        """
        docs = []
        for doc in documents:
            # Split long documents into chunks
            chunks = self.text_splitter.split_text(doc['content'])
            for chunk in chunks:
                docs.append(Document(
                    page_content=chunk,
                    metadata=doc.get('metadata', {})
                ))
        
        if self.vectorstore is None:
            self.vectorstore = Chroma.from_documents(
                documents=docs,
                embedding=self.embeddings,
                persist_directory=self.persist_directory
            )
        else:
            self.vectorstore.add_documents(docs)
        
        self.vectorstore.persist()
    
    def retrieve_context(self, query: str, k: int = 3) -> List[str]:
        """
        Retrieve relevant context for a query
        
        Args:
            query: The search query
            k: Number of documents to retrieve
            
        Returns:
            List of relevant text chunks
        """
        if self.vectorstore is None:
            return []
        
        results = self.vectorstore.similarity_search(query, k=k)
        return [doc.page_content for doc in results]
    
    def get_enhanced_context(self, position: str, question: str, answer: str) -> str:
        """
        Get enhanced context for evaluating an interview answer
        
        Args:
            position: Job position
            question: Interview question
            answer: User's answer
            
        Returns:
            Enhanced context string
        """
        # Retrieve relevant knowledge
        query = f"{position} {question}"
        contexts = self.retrieve_context(query, k=3)
        
        if not contexts:
            return ""
        
        enhanced_context = "\n\nRelevant Knowledge Base:\n"
        for i, context in enumerate(contexts, 1):
            enhanced_context += f"\n{i}. {context}\n"
        
        return enhanced_context
    
    def initialize_default_knowledge(self):
        """Initialize with some default interview knowledge"""
        default_docs = [
            {
                "content": """
                Technical Interview Best Practices:
                - Clear problem understanding and clarification
                - Systematic approach to problem-solving
                - Code quality and readability
                - Time and space complexity analysis
                - Edge case handling
                - Testing and debugging mindset
                """,
                "metadata": {"topic": "technical_interview", "type": "best_practices"}
            },
            {
                "content": """
                Behavioral Interview STAR Method:
                - Situation: Set the context
                - Task: Describe your responsibility
                - Action: Explain what you did
                - Result: Share the outcomes
                Good answers are specific, quantifiable, and demonstrate growth.
                """,
                "metadata": {"topic": "behavioral_interview", "type": "framework"}
            },
            {
                "content": """
                Common Software Engineering Topics:
                - Data Structures: Arrays, LinkedLists, Trees, Graphs, Hash Tables
                - Algorithms: Sorting, Searching, Dynamic Programming, Recursion
                - System Design: Scalability, Load Balancing, Caching, Databases
                - OOP Principles: Encapsulation, Inheritance, Polymorphism, Abstraction
                """,
                "metadata": {"topic": "software_engineering", "type": "concepts"}
            }
        ]
        
        self.add_documents(default_docs)


# Global RAG engine instance
rag_engine = RAGEngine()
