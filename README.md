# LernQuest - AI-Powered German Learning Platform

LernQuest is a full-stack web application that helps users learn German through AI-powered grammar correction, interactive quizzes, and gamified progress tracking.

## 🚀 Features

### Core Features
- **User Authentication**: Register, login, and profile management
- **AI Grammar Correction**: Real-time German grammar checking with detailed explanations
- **Interactive Quizzes**: Dynamically generated multiple-choice questions
- **Gamification System**: XP points, levels, badges, and leaderboards
- **Progress Tracking**: Detailed statistics and learning streaks
- **Responsive Design**: Modern UI with smooth animations

### AI-Powered Learning
- **Grammar Correction**: Uses LanguageTool and BERT models for accurate feedback
- **Quiz Generation**: AI-generated questions based on difficulty and category
- **Personalized Learning**: Adaptive content based on user level and progress

## 🛠 Tech Stack

### Frontend
- **React.js** - Modern React with hooks and context
- **Tailwind CSS** - Utility-first CSS framework
- **Framer Motion** - Smooth animations and transitions
- **React Router** - Client-side routing
- **Axios** - HTTP client for API calls

### Backend
- **FastAPI** - High-performance Python web framework
- **MongoDB** - NoSQL database for user data and progress
- **Motor** - Async MongoDB driver
- **JWT** - JSON Web Tokens for authentication
- **Pydantic** - Data validation and serialization

### AI & NLP
- **Transformers** - Hugging Face transformers library
- **LanguageTool** - Grammar checking engine
- **PyTorch** - Deep learning framework

## 📁 Project Structure

```
lernquest/
├── frontend/
│   ├── src/
│   │   ├── pages/          # React page components
│   │   ├── components/     # Reusable UI components
│   │   ├── context/        # React context providers
│   │   ├── services/       # API service functions
│   │   ├── App.js         # Main app component
│   │   └── index.js       # Entry point
│   ├── package.json       # Frontend dependencies
│   └── tailwind.config.js # Tailwind configuration
│
├── backend/
│   ├── main.py           # FastAPI application
│   ├── models/           # Pydantic models
│   ├── routes/           # API route handlers
│   ├── ai/              # AI and NLP modules
│   └── requirements.txt  # Python dependencies
│
├── database/
│   ├── connect.py       # Database connection
│   └── sample_data.json # Sample quiz data
│
└── README.md
```

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)
```bash
# Run the complete setup wizard
setup.bat
```

### Option 2: Manual Setup

#### Backend Setup
```bash
cd backend
pip install -r requirements.txt
python main.py
```
Backend: http://localhost:8000

#### Frontend Setup
```bash
cd frontend
npm install
npm start
```
Frontend: http://localhost:3000

### Option 3: Docker Development
```bash
docker-compose up --build
```
All services: http://localhost:8000 (backend), http://localhost:3000 (frontend)

## 🌐 Deployment

### Production Deployment (Recommended)

**Frontend:** [Vercel](https://vercel.com) (Free)
**Backend:** [Render](https://render.com) (Free tier)
**Database:** [MongoDB Atlas](https://mongodb.com/atlas) (Free tier)

**Total Cost:** $0/month using free tiers

### Automated Deployment

```bash
# Prepare for deployment
deploy.bat

# Push to GitHub to trigger GitHub Actions
git push origin main
```

**See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment instructions.**

## 📊 API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user info

### Grammar Correction
- `POST /api/grammar/correct` - Correct German text
- `GET /api/grammar/history` - Get correction history
- `GET /api/grammar/stats` - Get grammar statistics

### Quiz System
- `POST /api/quiz/generate` - Generate new quiz
- `GET /api/quiz/available` - Get available quizzes
- `POST /api/quiz/{quiz_id}/attempt` - Start quiz attempt
- `POST /api/quiz/{quiz_id}/submit` - Submit quiz answers

### User Management
- `GET /api/user/profile` - Get user profile
- `PUT /api/user/profile` - Update user profile
- `GET /api/user/stats` - Get user statistics
- `GET /api/user/leaderboard` - Get leaderboard
- `GET /api/user/achievements` - Get user achievements

## 🎮 Gamification Features

### XP System
- Grammar corrections: 1-10 XP based on accuracy
- Quiz questions: 10-15 XP per correct answer
- Quiz completion bonus: 50-100 XP based on score

### Levels
- A1 (Beginner) - 0 XP
- A2 (Elementary) - 500 XP
- B1 (Intermediate) - 1500 XP
- B2 (Upper Intermediate) - 3000 XP
- C1 (Advanced) - 5000 XP
- C2 (Proficient) - 8000 XP

### Badges
- **Quiz Debutant**: Complete your first quiz
- **Grammar Guru**: Use grammar correction 10 times
- **Streak Master**: Maintain a 7-day learning streak
- **XP Collector**: Earn 1000 total XP
- **Level Up!**: Reach level A2

## 🤖 AI Features

### Grammar Correction
- Uses LanguageTool for rule-based corrections
- BERT model for contextual analysis
- Provides detailed explanations for each correction
- Supports confidence scoring

### Quiz Generation
- Dynamic question generation from vocabulary database
- Multiple difficulty levels (A1-C2)
- Various categories (vocabulary, grammar, reading)
- Randomized options to prevent memorization

## 🎨 Design Features

- **Modern UI**: Clean, intuitive interface
- **Responsive Design**: Works on all device sizes
- **Smooth Animations**: Framer Motion animations
- **Progress Visualization**: XP bars, level badges, charts
- **Dark/Light Theme**: Theme switching capability

## 🔧 Development

### Adding New Quiz Data
Edit `database/sample_data.json` to add new vocabulary words or grammar questions:

```json
{
  "vocabulary": [
    {
      "german": "Haus",
      "english": "house",
      "category": "nouns",
      "difficulty": "A1",
      "example": "Das Haus ist groß."
    }
  ],
  "grammar": [
    {
      "question": "Complete the sentence: Ich _____ ein Student.",
      "options": ["bin", "bist", "ist", "sind"],
      "correct": "bin",
      "explanation": "Use 'bin' for first person singular with 'sein'",
      "difficulty": "A1",
      "category": "verb_conjugation"
    }
  ]
}
```

### Customizing AI Models
Modify `backend/ai/grammar_correction.py` to use different models or add new correction rules.

## 🚀 Deployment

### Frontend (Vercel)
1. Connect your GitHub repository to Vercel
2. Set environment variables in Vercel dashboard
3. Deploy automatically on push

### Backend (Render/Heroku)
1. Connect your GitHub repository
2. Set environment variables
3. Deploy with automatic builds

### Database (MongoDB Atlas)
1. Create a free MongoDB Atlas cluster
2. Get connection string
3. Update `MONGODB_URL` in environment variables

## 📈 Performance Optimization

- **Database Indexing**: Optimized queries for fast leaderboard loading
- **Caching**: Redis caching for frequently accessed data
- **Image Optimization**: Compressed assets for faster loading
- **Code Splitting**: React lazy loading for better performance

## 🔒 Security

- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: Bcrypt password encryption
- **Input Validation**: Pydantic model validation
- **CORS Protection**: Configured cross-origin policies
- **Rate Limiting**: API rate limiting to prevent abuse

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Hugging Face** for transformer models
- **LanguageTool** for grammar checking
- **MongoDB** for the database
- **FastAPI** for the web framework
- **React** for the frontend framework

## 📞 Support

For support, email support@lernquest.com or join our Discord community.

---

**Happy Learning! 🎓**