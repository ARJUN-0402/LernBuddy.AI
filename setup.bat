@echo off
echo 🚀 LernQuest Setup Wizard
echo ========================
echo.
echo This will set up the complete LernQuest application.
echo Make sure you have Node.js, Python, and MongoDB installed.
echo.

pause

echo.
echo Setting up backend...
echo -------------------
cd backend
call setup.bat
cd ..

echo.
echo Setting up frontend...
echo --------------------
cd frontend
call setup.bat
cd ..

echo.
echo 🎉 Setup Complete!
echo ==================
echo.
echo To start the application:
echo.
echo 1. Start the backend:
echo    cd backend
echo    python main.py
echo.
echo 2. In another terminal, start the frontend:
echo    cd frontend
echo    npm start
echo.
echo The app will be available at:
echo - Frontend: http://localhost:3000
echo - Backend API: http://localhost:8000
echo.
echo Demo credentials:
echo - Username: demo
echo - Password: demo123
echo.
pause