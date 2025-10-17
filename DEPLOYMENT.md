# 🚀 LernQuest Deployment Guide

This guide covers multiple deployment options for LernQuest, from development to production.

## 📋 Table of Contents

- [Quick Start](#quick-start)
- [Local Development](#local-development)
- [Production Deployment](#production-deployment)
- [GitHub Actions](#github-actions)
- [Environment Variables](#environment-variables)
- [Troubleshooting](#troubleshooting)

## 🚀 Quick Start

### Option 1: Automated Deployment (Recommended)

```bash
# Run the deployment script
deploy.bat
```

This script will:
- Check prerequisites (Git, GitHub CLI)
- Set up deployment configuration
- Push to GitHub
- Guide you through platform setup

### Option 2: Manual Deployment

Follow the step-by-step instructions below.

## 🛠 Local Development

### Prerequisites

- **Node.js** 18+ ([Download](https://nodejs.org/))
- **Python** 3.9+ ([Download](https://python.org/))
- **MongoDB** ([Download](https://mongodb.com/)) or use MongoDB Atlas
- **Git** ([Download](https://git-scm.com/))

### Backend Setup

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env file with your MongoDB URL

# Start the server
python main.py
```

Backend will be available at: http://localhost:8000

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Set up environment variables
cp .env.example .env
# Edit .env file with your API URL

# Start the development server
npm start
```

Frontend will be available at: http://localhost:3000

### Docker Development (Alternative)

```bash
# Start all services with Docker Compose
docker-compose up --build

# Services will be available at:
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# MongoDB: localhost:27017
```

## 🌐 Production Deployment

### Option A: Render + Vercel (Recommended)

#### Step 1: Deploy Backend to Render

1. **Create Render Account**: Sign up at [render.com](https://render.com)

2. **Connect Repository**:
   - Go to Render Dashboard
   - Click "New" → "Blueprint"
   - Connect your GitHub repository

3. **Configure Backend Service**:
   - **Name**: `lernquest-backend`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python main.py`

4. **Environment Variables**:
   ```env
   MONGODB_URL=your-mongodb-atlas-connection-string
   DATABASE_NAME=lernquest
   SECRET_KEY=your-secret-key
   ENVIRONMENT=production
   DEBUG=false
   ```

5. **Deploy**: Click "Create Web Service"

#### Step 2: Deploy Frontend to Vercel

1. **Create Vercel Account**: Sign up at [vercel.com](https://vercel.com)

2. **Import Project**:
   - Click "Import Project"
   - Connect your GitHub repository
   - Select the `frontend` directory

3. **Configure Settings**:
   - **Framework Preset**: `Create React App`
   - **Root Directory**: `./frontend`

4. **Environment Variables**:
   ```env
   REACT_APP_API_URL=https://your-backend-domain.onrender.com
   REACT_APP_ENVIRONMENT=production
   ```

5. **Deploy**: Click "Deploy"

### Option B: Heroku + Netlify

#### Backend (Heroku)

```bash
# Install Heroku CLI
# https://devcenter.heroku.com/articles/heroku-cli

# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Set environment variables
heroku config:set MONGODB_URL=your-mongodb-url
heroku config:set SECRET_KEY=your-secret-key

# Deploy
git add .
git commit -m "Deploy to Heroku"
git push heroku main
```

#### Frontend (Netlify)

1. **Connect to Netlify**: [netlify.com](https://netlify.com)
2. **Deploy settings**: Drag and drop `frontend/build` folder
3. **Set redirect rule** for API calls to your Heroku backend

### Option C: DigitalOcean App Platform

1. **Create App**: Go to [DigitalOcean App Platform](https://cloud.digitalocean.com/apps)
2. **Connect Repository**: Link your GitHub repo
3. **Configure Services**:
   - **Frontend**: `frontend/` directory, Node.js runtime
   - **Backend**: `backend/` directory, Python runtime
4. **Set Environment Variables** for both services
5. **Deploy**

## 🔧 GitHub Actions (CI/CD)

The project includes automated deployment workflows:

### Features

- ✅ **Automated Testing** on pull requests
- ✅ **Code Quality Checks** (linting, security)
- ✅ **Multi-environment Deployment** (staging/production)
- ✅ **Rollback Support** on failures

### Setup

1. **GitHub Repository**: Create a new repository on GitHub

2. **Enable GitHub Actions**:
   - Go to repository Settings → Actions
   - Enable "Allow all actions"

3. **Set Secrets**:
   ```bash
   # In your GitHub repository:
   # Settings → Secrets and variables → Actions

   RENDER_API_KEY=your-render-api-key
   VERCEL_TOKEN=your-vercel-token
   VERCEL_ORG_ID=your-vercel-org-id
   MONGODB_URL=your-production-mongodb-url
   ```

4. **Deploy**:
   ```bash
   git push origin main
   ```

### Workflow Triggers

- **Push to `main`**: Production deployment
- **Push to `develop`**: Preview deployment
- **Pull Request**: Code quality checks

## 🔐 Environment Variables

### Backend (.env)

```env
# Required
MONGODB_URL=mongodb+srv://user:pass@cluster.mongodb.net/db
SECRET_KEY=your-super-secret-key

# Optional
REDIS_URL=redis://localhost:6379
SMTP_SERVER=smtp.gmail.com
HUGGINGFACE_API_TOKEN=your-token
```

### Frontend (.env)

```env
# Required
REACT_APP_API_URL=https://your-backend-domain.com

# Optional
REACT_APP_GOOGLE_ANALYTICS_ID=your-ga-id
REACT_APP_ENABLE_SPEECH_RECOGNITION=false
```

## 📊 Database Setup

### MongoDB Atlas (Recommended)

1. **Create Account**: [mongodb.com/atlas](https://mongodb.com/atlas)
2. **Create Cluster**: Choose free tier
3. **Database Access**: Create user with read/write permissions
4. **Network Access**: Add IP whitelist (0.0.0.0/0 for development)
5. **Connection String**: Copy and use in environment variables

### Local MongoDB

```bash
# Install MongoDB locally
# https://docs.mongodb.com/manual/installation/

# Start MongoDB service
sudo systemctl start mongod

# Use connection string: mongodb://localhost:27017
```

## 🔍 Monitoring & Logs

### Render Dashboard
- **Backend Logs**: Render → Your Service → Logs
- **Metrics**: CPU, Memory, Response times

### Vercel Dashboard
- **Frontend Logs**: Vercel → Your Project → Functions
- **Analytics**: Real user monitoring

### MongoDB Atlas
- **Database Logs**: Atlas → Clusters → Your Cluster → Logs
- **Performance**: Atlas → Clusters → Performance

## 🚨 Troubleshooting

### Common Issues

**1. Build Failures**
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

**2. MongoDB Connection Issues**
```bash
# Test connection
python -c "import pymongo; client = pymongo.MongoClient('your-connection-string'); print(client.test)"
```

**3. CORS Errors**
- Update `CORS_ORIGINS` in backend `.env`
- Redeploy backend after changes

**4. Port Already in Use**
```bash
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process
taskkill /PID <PID> /F
```

### Getting Help

1. **Check Logs**: Always check platform dashboards first
2. **Test Locally**: Verify everything works locally
3. **Environment Variables**: Double-check all required variables
4. **Dependencies**: Ensure all packages are installed correctly

## 🎯 Deployment Checklist

- [ ] MongoDB Atlas cluster created and configured
- [ ] Environment variables set in deployment platform
- [ ] Domain names configured (optional)
- [ ] SSL certificates enabled (automatic on most platforms)
- [ ] Database seeded with sample data (if needed)
- [ ] Email notifications configured (optional)
- [ ] Monitoring and alerts set up (optional)

## 📞 Support

For deployment issues:
- **Render**: [help.render.com](https://help.render.com)
- **Vercel**: [vercel.com/support](https://vercel.com/support)
- **MongoDB Atlas**: [support.mongodb.com](https://support.mongodb.com)

---

**Happy Deploying! 🚀**