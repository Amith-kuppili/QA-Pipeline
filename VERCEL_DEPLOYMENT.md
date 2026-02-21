# Vercel Deployment Guide - Compliance QA Pipeline

## Overview
This guide walks you through deploying the Compliance QA Pipeline to Vercel, which will host your FastAPI application as serverless functions.

## Prerequisites
Before you begin, make sure you have:
1. A **Vercel account** (free at https://vercel.com)
2. **Git installed** on your machine
3. A **GitHub account** (recommended for easier deployment)
4. The **Vercel CLI** installed (optional but recommended)
5. All required **environment variables** configured

## Step 1: Prepare Your Project

### 1.1 Ensure all files are in place:
```
ComplianceQAPipeline/
├── api/                          # ← NEW: Vercel serverless functions
│   └── index.py                  # ← NEW: Main API handler
├── backend/                       # Existing backend code
├── vercel.json                   # ← NEW: Vercel configuration
├── requirements.txt              # ← NEW: Python dependencies
├── .env                          # ← MUST: Configuration file
└── ... (other files)
```

### 1.2 Update .env file with all required variables:

Create or update your `.c:\Users\amith\Downloads\ComplianceQAPipeline\.env` file:

```env
# --- AZURE STORAGE ---
AZURE_STORAGE_CONNECTION_STRING="your-azure-storage-connection-string"

# --- OLLAMA/LLM CONFIGURATION ---
OLLAMA_MODEL_NAME="gpt-4-turbo"
OLLAMA_API_BASE_URL="http://localhost:11434"

# --- AZURE OPENAI 
AZURE_OPENAI_CHAT_DEPLOYMENT="your-deployment-name"
AZURE_OPENAI_EMBEDDING_DEPLOYMENT="text-embedding-3-small"

# --- AZURE AI SEARCH (Knowledge Base) ---
AZURE_SEARCH_ENDPOINT="https://your-search-service.search.windows.net"
AZURE_SEARCH_API_KEY="your-search-api-key"
AZURE_SEARCH_INDEX_NAME="compliance-rules"

# --- AZURE VIDEO INDEXER ---
AZURE_VI_NAME="your-vi-name"
AZURE_VI_LOCATION="trial"
AZURE_VI_ACCOUNT_ID="your-account-id"
AZURE_SUBSCRIPTION_ID="your-subscription-id"
AZURE_RESOURCE_GROUP="your-resource-group"

# --- OBSERVABILITY ---
APPLICATIONINSIGHTS_CONNECTION_STRING="your-connection-string"

# --- LANGSMITH (Optional - for tracing)
LANGCHAIN_TRACING_V2=false
LANGCHAIN_ENDPOINT=""
LANGCHAIN_API_KEY=""
LANGCHAIN_PROJECT=""
```

## Step 2: Upload to GitHub

### 2.1 Initialize Git repository (if not already done):
```powershell
cd c:\Users\amith\Downloads\ComplianceQAPipeline
git init
git add .
git commit -m "Initial commit: Compliance QA Pipeline with Vercel setup"
```

### 2.2 Create a GitHub repository:
1. Go to https://github.com/new
2. Create repository named `ComplianceQAPipeline`
3. **Do NOT** initialize with README (you already have one)

### 2.3 Push code to GitHub:
```powershell
git remote add origin https://github.com/YOUR_USERNAME/ComplianceQAPipeline.git
git branch -M main
git push -u origin main
```

**Note:** You'll be prompted for authentication. Use your GitHub personal access token (not your password).

## Step 3: Deploy to Vercel

### Option A: Using GitHub (Recommended)

1. **Go to Vercel Dashboard:**
   - Visit https://vercel.com/dashboard
   - Click "Add New..." → "Project"

2. **Import from Git:**
   - Select "GitHub" as the source
   - Authorize Vercel to access your GitHub account
   - Search for and select `ComplianceQAPipeline` repository

3. **Configure Project:**
   - **Project Name:** `compliance-qa-pipeline` (or your choice)
   - **Framework Preset:** Python
   - **Build Command:** `pip install -r requirements.txt`
   - **Output Directory:** `.` (root)
   - **Environment Variables:** Add all variables from your `.env` file
     - Click "Add" for each variable and paste values
   - Click "Deploy"

4. **Set Environment Variables in Vercel:**
   ```
   AZURE_STORAGE_CONNECTION_STRING=xxx
   OLLAMA_MODEL_NAME=gpt-4-turbo
   OLLAMA_API_BASE_URL=http://localhost:11434
   AZURE_OPENAI_CHAT_DEPLOYMENT=xxx
   AZURE_OPENAI_EMBEDDING_DEPLOYMENT=xxx
   AZURE_SEARCH_ENDPOINT=xxx
   AZURE_SEARCH_API_KEY=xxx
   AZURE_SEARCH_INDEX_NAME=compliance-rules
   AZURE_VI_NAME=xxx
   AZURE_VI_LOCATION=trial
   AZURE_VI_ACCOUNT_ID=xxx
   AZURE_SUBSCRIPTION_ID=xxx
   AZURE_RESOURCE_GROUP=xxx
   APPLICATIONINSIGHTS_CONNECTION_STRING=xxx
   LANGCHAIN_TRACING_V2=false
   ```

### Option B: Using Vercel CLI

1. **Install Vercel CLI:**
   ```powershell
   npm install -g vercel
   ```

2. **Login to Vercel:**
   ```powershell
   vercel login
   ```

3. **Deploy from project directory:**
   ```powershell
   cd c:\Users\amith\Downloads\ComplianceQAPipeline
   vercel
   ```

4. **Follow the prompts:**
   - Set project name
   - Confirm framework (Python)
   - Add environment variables when prompted

## Step 4: Verify Deployment

### 4.1 Check Vercel Dashboard:
- Visit https://vercel.com/dashboard
- Find your `compliance-qa-pipeline` project
- Check the deployment status (should be blue "Ready")

### 4.2 Test API endpoints:

Your deployed API will be available at:
```
https://your-project-name.vercel.app
```

**Health Check:**
```bash
curl https://your-project-name.vercel.app/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "service": "Compliance QA Pipeline API"
}
```

**Audit Endpoint (POST):**
```bash
curl -X POST https://your-project-name.vercel.app/audit \
  -H "Content-Type: application/json" \
  -d '{"video_url": "https://youtube.com/watch?v=xxx"}'
```

## Step 5: Configure Custom Domain (Optional)

1. In Vercel Dashboard, go to your project
2. Click "Settings" → "Domains"
3. Add your custom domain (e.g., `api.yourdomain.com`)
4. Follow DNS configuration instructions

## Step 6: Monitor & Troubleshoot

### 6.1 View Logs:
- Vercel Dashboard → Your Project → Deployments
- Click the latest deployment
- Go to "Functions" tab to see logs

### 6.2 Common Issues:

**❌ "Module not found" errors:**
- Ensure all dependencies are in `requirements.txt`
- Check that imports use correct paths
- Verify `api/index.py` exists

**❌ Environment variables not loading:**
- Redeploy after adding variables to Vercel
- Variables set locally won't sync automatically
- Check spelling matches exactly

**❌ 502 Bad Gateway:**
- Check function logs in Vercel dashboard
- Ensure all Azure services are accessible
- Verify API keys are correct and active

**❌ Timeout errors:**
- Video processing takes time
- Increase timeout in `vercel.json` (max 60 seconds for hobby tier)
- Consider async processing for large videos

## Step 7: Continuous Deployment

Your project now auto-deploys when you push to GitHub:

```powershell
# Make changes locally
git add .
git commit -m "Update: Fixed bug in compliance checker"
git push origin main

# Vercel automatically detects changes and deploys
# Check https://vercel.com/dashboard for deployment status
```

## Production Checklist

- [ ] All environment variables configured in Vercel
- [ ] Azure services (Storage, Search, Video Indexer) are accessible
- [ ] .env file is in .gitignore (never commit secrets)
- [ ] Health check endpoint returns 200 OK
- [ ] Audit endpoint can process a test video
- [ ] Error handling works properly
- [ ] Logs are viewable in Vercel dashboard
- [ ] Custom domain configured (if needed)
- [ ] API rate limiting configured (if needed)

## Summary

Your Compliance QA Pipeline is now:
✅ **Globally deployed** on Vercel's CDN
✅ **Auto-scaling** based on traffic
✅ **Auto-deploying** from GitHub
✅ **Monitoring** through Vercel dashboard
✅ **Production-ready** with custom domains

For more help:
- Vercel Docs: https://vercel.com/docs
- FastAPI on Vercel: https://vercel.com/guides/python
- GitHub Issues: Create issue in your repository
