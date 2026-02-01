# AI Interview Intelligence Platform

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.128.0-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A production-ready AI-powered interview system with advanced evaluation capabilities, multi-tenant SaaS architecture, and cost controls.

## 🚀 Features

- **AI-Powered Evaluation** - Multi-stage evaluation pipeline with GPT-4
- **Multi-User Authentication** - JWT-based secure authentication
- **Async Processing** - Non-blocking background tasks for AI evaluation
- **Cost Controls** - Daily quotas (20 evaluations, 50k tokens per user)
- **Usage Tracking** - Per-user usage statistics and limits
- **Performance Analytics** - Identify failure patterns across interviews
- **Production-Ready** - Docker support, structured logging, error handling

## 📋 Quick Start

### Prerequisites
- Python 3.11+
- OpenAI API key

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/ai-interview-system.git
cd ai-interview-system

# Install dependencies
cd backend
python -m pip install -r requirements-simple.txt

# Configure environment
copy .env.example .env
# Add your OPENAI_API_KEY to .env

# Run the server
python -m uvicorn app.main:app --reload --port 8001
```

### Access the Application
- **API Docs**: http://localhost:8001/docs
- **Frontend**: http://localhost:8001/app
- **Health Check**: http://localhost:8001/health

## 📚 Documentation

- [Quick Start Guide](QUICKSTART.md)
- [Deployment Guide](DEPLOYMENT.md)
- [Setup Instructions](SETUP.md)

## 🏗️ Architecture

```
Frontend (HTML/JS)
    ↓
FastAPI Backend
    ├── Auth Service (JWT)
    ├── Interview Service
    ├── AI Evaluator (GPT-4)
    └── Usage Service (Quotas)
    ↓
Background Workers
    └── Async AI Evaluation
    ↓
Data Layer
    └── SQLite/PostgreSQL
```

## 🔧 Tech Stack

- **Backend**: FastAPI, SQLAlchemy, Pydantic
- **AI**: OpenAI GPT-4
- **Auth**: JWT (python-jose, passlib)
- **Database**: SQLite (dev), PostgreSQL (prod)
- **Deployment**: Docker, Docker Compose

## 📡 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user info

### Interviews
- `POST /api/interviews/` - Create interview
- `GET /api/interviews/` - List interviews
- `POST /api/interviews/{id}/questions` - Generate question
- `POST /api/interviews/{id}/questions/{qid}/answer` - Submit answer

### Analytics
- `GET /api/interviews/performance-analysis` - Analyze patterns
- `GET /api/interviews/usage-stats` - Check quota

## 🐳 Docker Deployment

```bash
# Using Docker Compose
docker-compose up -d

# Or build manually
cd backend
docker build -t ai-interview-system .
docker run -p 8001:8001 -e OPENAI_API_KEY=your_key ai-interview-system
```

## 🔒 Security

- JWT authentication
- Password hashing (bcrypt)
- User data isolation
- Environment-based secrets
- CORS configuration

## 📊 Features

### Multi-Stage Evaluation
1. **Answer Decomposition** - 5-dimension analysis
2. **Rubric Scoring** - 4-category scoring (0-10)
3. **Comprehensive Feedback** - Strengths, improvements, suggestions

### Cost Controls
- Daily evaluation limit: 20 per user
- Daily token limit: 50,000 per user
- Automatic quota enforcement

### Async Processing
- Non-blocking AI evaluation
- Background task queue
- Status tracking: `pending` → `evaluating` → `complete`

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- Built with FastAPI and OpenAI GPT-4
- Inspired by modern SaaS architectures

## 📞 Support

For issues or questions, please open an issue on GitHub.

---

**Built with ❤️ for better interview preparation**
