# Quick Start Guide

## Installation & Setup

### 1. Install Dependencies
```powershell
# In PowerShell, use python -m pip
cd C:\Users\Lokesh\Downloads\projects\ai-interview-system\backend
python -m pip install -r requirements.txt
```

### 2. Configure Environment
```powershell
# Copy the example environment file
copy .env.example .env

# Then edit .env and add your OpenAI API key
# OPENAI_API_KEY=your_key_here
```

### 3. Run the Server
```powershell
python -m uvicorn app.main:app --reload
```

### 4. Access the Application
- **API Documentation**: http://localhost:8000/docs
- **Frontend**: http://localhost:8000/app
- **Health Check**: http://localhost:8000/health

## Quick Test

1. **Register a user** via http://localhost:8000/docs
2. **Login** to get JWT token
3. **Create interview** with position and difficulty
4. **Generate question** for the interview
5. **Submit answer** and get AI evaluation

## Troubleshooting

### Issue: "pip is not recognized"
**Solution**: Use `python -m pip` instead of `pip`

### Issue: "No module named 'fastapi'"
**Solution**: Install dependencies first:
```powershell
python -m pip install -r requirements.txt
```

### Issue: "OpenAI API error"
**Solution**: Add your API key to `.env` file:
```
OPENAI_API_KEY=sk-your-key-here
```

### Issue: Port 8000 already in use
**Solution**: Use a different port:
```powershell
python -m uvicorn app.main:app --reload --port 8001
```

## Project Structure
```
ai-interview-system/
├── backend/          # FastAPI backend
│   ├── app/         # Application code
│   └── .env         # Your environment variables (create this)
└── frontend/        # HTML/JS frontend
```

## Next Steps

1. ✅ Install dependencies
2. ✅ Configure .env with OpenAI key
3. ✅ Run the server
4. ✅ Test via Swagger UI at /docs
5. ✅ Deploy (see DEPLOYMENT.md)

---

**Need help?** Check README.md for full documentation!
