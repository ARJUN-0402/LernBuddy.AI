from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database connection
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "lernquest")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    app.mongodb_client = AsyncIOMotorClient(MONGODB_URL)
    app.mongodb = app.mongodb_client[DATABASE_NAME]
    print(f"Connected to MongoDB: {DATABASE_NAME}")
    yield
    # Shutdown
    app.mongodb_client.close()
    print("Disconnected from MongoDB")

# Create FastAPI app
app = FastAPI(
    title="LernQuest API",
    description="AI-powered German Learning Platform Backend",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://lernquest.vercel.app"],  # React dev server and production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Import routes after app creation to avoid circular imports
from routes import auth_routes, grammar_routes, quiz_routes, user_routes

# Include routers
app.include_router(auth_routes.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(grammar_routes.router, prefix="/api/grammar", tags=["Grammar Correction"])
app.include_router(quiz_routes.router, prefix="/api/quiz", tags=["Quiz"])
app.include_router(user_routes.router, prefix="/api/user", tags=["User Management"])

@app.get("/")
async def root():
    return {"message": "LernQuest API is running!", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    try:
        # Check database connection
        await app.mongodb.command("ping")
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Database connection failed: {str(e)}")

# Dependency to get database
async def get_database():
    return app.mongodb

# Dependency to get current user (placeholder for now)
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    # TODO: Implement JWT token validation
    return {"user_id": "demo_user", "username": "demo"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)