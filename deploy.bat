@echo off
echo 🚀 LernQuest Deployment Script
echo =============================
echo.

REM Check if GitHub CLI is installed
gh --version >nul 2>&1
if errorlevel 1 (
    echo ❌ GitHub CLI is not installed.
    echo Please install it from: https://cli.github.com/
    echo.
    pause
    exit /b 1
)

REM Check if user is logged in to GitHub
gh auth status >nul 2>&1
if errorlevel 1 (
    echo 🔐 Please login to GitHub CLI first:
    echo gh auth login
    echo.
    pause
    exit /b 1
)

echo 📦 Preparing deployment...
echo.

REM Check if we're in a git repository
git --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Git is not installed.
    echo Please install Git from: https://git-scm.com/
    echo.
    pause
    exit /b 1
)

REM Check git status
git status >nul 2>&1
if errorlevel 1 (
    echo ❌ Not in a git repository.
    echo Please initialize git: git init
    echo.
    pause
    exit /b 1
)

echo 🔄 Checking git status...
git status --porcelain >nul 2>&1
if not errorlevel 1 (
    echo ⚠️  You have uncommitted changes.
    echo Please commit or stash them before deployment.
    echo.
    pause
    exit /b 1
)

echo ✅ Git status clean
echo.

REM Create deployment branch if it doesn't exist
git show-ref --verify --quiet refs/heads/deploy
if errorlevel 1 (
    echo 🌿 Creating deploy branch...
    git checkout -b deploy
) else (
    echo 🌿 Switching to deploy branch...
    git checkout deploy
)

echo 🔄 Pulling latest changes...
git pull origin main

echo 📝 Committing deployment files...
git add .
git commit -m "Add deployment configuration files" >nul 2>&1
if errorlevel 1 (
    echo ℹ️  No changes to commit
) else (
    echo ✅ Committed deployment files
)

echo 🚀 Pushing to GitHub...
git push origin deploy

echo.
echo 🎉 Deployment preparation complete!
echo.
echo Next steps:
echo 1. Go to your GitHub repository
echo 2. Create a new repository (if not exists)
echo 3. Push your code: git push origin main
echo 4. Deploy to Render and Vercel using the configuration files
echo.
echo Configuration files created:
echo - .github/workflows/deploy.yml (GitHub Actions)
echo - render.yaml (Render deployment)
echo - vercel.json (Vercel deployment)
echo - Dockerfile (Container deployment)
echo - docker-compose.yml (Local development)
echo.
echo For detailed instructions, see README.md
echo.

pause