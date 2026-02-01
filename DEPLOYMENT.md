# Deployment Guide

## 🚀 Deployment Options

### Option 1: Local Development

1. **Install Dependencies**
```bash
cd backend
pip install -r requirements.txt
```

2. **Configure Environment**
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

3. **Run Server**
```bash
uvicorn app.main:app --reload
```

Access at: `http://localhost:8000`

---

### Option 2: Docker (Recommended)

1. **Build Image**
```bash
cd backend
docker build -t ai-interview-system .
```

2. **Run Container**
```bash
docker run -p 8000:8000 \
  -e OPENAI_API_KEY=your_key \
  -e SECRET_KEY=your_secret \
  ai-interview-system
```

---

### Option 3: Docker Compose (Production)

1. **Set Environment Variables**
```bash
export OPENAI_API_KEY=your_key
export SECRET_KEY=your_secret
```

2. **Start Services**
```bash
docker-compose up -d
```

This starts:
- PostgreSQL database
- FastAPI backend
- Redis cache (optional)

---

### Option 4: Cloud Deployment (AWS/GCP/Azure)

#### AWS Elastic Beanstalk

1. **Install EB CLI**
```bash
pip install awsebcli
```

2. **Initialize**
```bash
cd backend
eb init -p python-3.11 ai-interview-system
```

3. **Create Environment**
```bash
eb create production-env
```

4. **Set Environment Variables**
```bash
eb setenv OPENAI_API_KEY=your_key SECRET_KEY=your_secret
```

5. **Deploy**
```bash
eb deploy
```

#### Google Cloud Run

1. **Build and Push**
```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/ai-interview-system
```

2. **Deploy**
```bash
gcloud run deploy ai-interview-system \
  --image gcr.io/PROJECT_ID/ai-interview-system \
  --platform managed \
  --set-env-vars OPENAI_API_KEY=your_key
```

#### Heroku

1. **Create App**
```bash
heroku create ai-interview-system
```

2. **Set Environment**
```bash
heroku config:set OPENAI_API_KEY=your_key
heroku config:set SECRET_KEY=your_secret
```

3. **Deploy**
```bash
git push heroku main
```

---

## 📊 Production Checklist

### Security
- [ ] Change SECRET_KEY in production
- [ ] Use strong passwords
- [ ] Enable HTTPS
- [ ] Configure CORS properly
- [ ] Set up firewall rules

### Database
- [ ] Use PostgreSQL in production
- [ ] Set up automated backups
- [ ] Configure connection pooling
- [ ] Enable SSL connections

### Monitoring
- [ ] Set up logging aggregation
- [ ] Configure error tracking (Sentry)
- [ ] Set up uptime monitoring
- [ ] Configure alerts

### Performance
- [ ] Enable Redis caching
- [ ] Configure CDN for frontend
- [ ] Optimize database indexes
- [ ] Set up load balancing

### Cost Control
- [ ] Monitor OpenAI API usage
- [ ] Set up billing alerts
- [ ] Review usage quotas
- [ ] Optimize token usage

---

## 🔧 Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | Yes | - | OpenAI API key |
| `OPENAI_MODEL` | No | gpt-4-turbo-preview | Model to use |
| `DATABASE_URL` | No | SQLite | Database connection string |
| `SECRET_KEY` | Yes | - | JWT secret key |
| `DAILY_EVAL_LIMIT` | No | 20 | Daily evaluation limit per user |
| `DAILY_TOKEN_LIMIT` | No | 50000 | Daily token limit per user |

---

## 📈 Scaling

### Horizontal Scaling
- Use load balancer (Nginx, AWS ALB)
- Run multiple backend instances
- Share database and Redis

### Vertical Scaling
- Increase container resources
- Optimize database queries
- Use connection pooling

### Database Scaling
- Read replicas for queries
- Write master for updates
- Connection pooling

---

## 🛠️ Maintenance

### Database Migrations
```bash
alembic revision --autogenerate -m "description"
alembic upgrade head
```

### Backup Database
```bash
# PostgreSQL
pg_dump -U user dbname > backup.sql

# Restore
psql -U user dbname < backup.sql
```

### View Logs
```bash
# Docker
docker logs interview_backend

# Docker Compose
docker-compose logs -f backend
```

### Update Application
```bash
git pull origin main
docker-compose down
docker-compose up -d --build
```

---

## 🔍 Troubleshooting

### Issue: OpenAI API errors
- Check API key is valid
- Verify quota not exceeded
- Check network connectivity

### Issue: Database connection failed
- Verify DATABASE_URL is correct
- Check database is running
- Verify credentials

### Issue: High latency
- Enable Redis caching
- Optimize database queries
- Check network latency

---

## 📞 Support

For deployment issues, check:
1. Application logs
2. Database logs
3. Environment variables
4. Network connectivity

---

**Ready for Production!** 🚀
