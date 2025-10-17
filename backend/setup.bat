@echo off
echo Setting up LernQuest Backend...
echo.

echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo Setup complete! To start the server, run:
echo   python main.py
echo.
echo The API will be available at http://localhost:8000
echo.
echo Make sure to:
echo 1. Set up your MongoDB connection in .env file
echo 2. Update MONGODB_URL if needed
echo.
pause