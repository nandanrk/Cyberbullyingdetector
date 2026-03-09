# Cyberbullying Detection System - Complete Setup Guide

A full-stack AI-powered cyberbullying detection system with MongoDB Atlas authentication, ensemble ML models, and modern React UI.

## 🏗️ Architecture

```
┌─────────────────┐
│  React Frontend │ (Port 3000)
│  - Login/Signup │
│  - Dashboard    │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  Node.js API    │ (Port 4000)
│  - Auth (JWT)   │
│  - MongoDB      │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  Python ML API  │ (Port 5000)
│  - 5 ML Models  │
│  - Ensemble     │
└─────────────────┘
```

## ✨ Features

### Authentication
- ✅ User registration and login
- ✅ JWT-based authentication
- ✅ MongoDB Atlas for user storage
- ✅ Password hashing with bcrypt
- ✅ Protected routes
- ✅ Analysis history tracking

### ML Detection
- ✅ 5 ML models (Naive Bayes, 2×SVM, CNN, DNN)
- ✅ Ensemble predictions
- ✅ Multi-output classification:
  - Binary (is bullying?)
  - Offense type (harassment, hate speech, etc.)
  - Severity level (low, medium, high)
- ✅ Automated recommendations

### UI/UX
- ✅ Beautiful login/signup pages
- ✅ Animated gradient backgrounds
- ✅ Glassmorphism design
- ✅ Responsive layout
- ✅ Real-time analysis
- ✅ User dashboard with logout

## 🚀 Quick Start

### Prerequisites
- Node.js 16+ and npm
- Python 3.11+
- MongoDB Atlas account

### 1. Clone and Setup

```bash
cd CyberBullyingDetector
```

### 2. Backend Setup

```bash
cd backend

# Install dependencies
npm install

# Configure MongoDB Atlas
# Follow backend/MONGODB_SETUP.md for detailed instructions

# Edit .env file with your MongoDB URI and JWT secret
# See .env.example for template

# Start backend server
npm start
```

Backend will run on **http://localhost:4000**

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies (already done)
# npm install

# Start development server
npm run dev
```

Frontend will run on **http://localhost:3000**

### 4. ML Models Setup (Optional - works with mock data without this)

```bash
cd ml-models

# Activate virtual environment
.\venv\Scripts\activate

# Download dataset (see ml-models/DATASET_SETUP.md)

# Train models
python src/train_all.py

# Start ML API
python src/model_api.py
```

ML API will run on **http://localhost:5000**

## 📁 Project Structure

```
CyberBullyingDetector/
├── frontend/                 # React application
│   ├── src/
│   │   ├── components/
│   │   │   ├── Login.jsx           # Login page
│   │   │   ├── Signup.jsx          # Signup page
│   │   │   ├── Dashboard.jsx       # Main dashboard
│   │   │   ├── InputForm.jsx       # Text input
│   │   │   └── ResultsDisplay.jsx  # Results
│   │   ├── App.jsx           # Main app with auth routing
│   │   └── index.css         # Global styles
│   └── package.json
│
├── backend/                  # Node.js + Express API
│   ├── src/
│   │   ├── models/
│   │   │   └── User.js             # User model
│   │   ├── controllers/
│   │   │   ├── authController.js   # Auth logic
│   │   │   └── analysisController.js # Analysis logic
│   │   ├── routes/
│   │   │   ├── authRoutes.js       # Auth endpoints
│   │   │   └── analysisRoutes.js   # Analysis endpoints
│   │   ├── middleware/
│   │   │   └── auth.js             # JWT middleware
│   │   ├── config/
│   │   │   └── database.js         # MongoDB connection
│   │   └── server.js         # Express server
│   ├── .env                  # Environment variables
│   ├── MONGODB_SETUP.md      # MongoDB setup guide
│   └── package.json
│
└── ml-models/                # Python ML models
    ├── src/
    │   ├── config.py
    │   ├── data_preprocessing.py
    │   ├── feature_extraction.py
    │   ├── train_traditional_models.py
    │   ├── train_deep_models.py
    │   ├── model_api.py
    │   └── train_all.py
    ├── data/                 # Dataset directory
    ├── models/               # Trained models
    └── requirements.txt
```

## 🔐 Environment Variables

### Backend (.env)
```env
MONGODB_URI=your-mongodb-atlas-connection-string
JWT_SECRET=your-secret-key
PORT=4000
NODE_ENV=development
ML_API_URL=http://localhost:5000
FRONTEND_URL=http://localhost:3000
```

## 📡 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user (protected)
- `PUT /api/auth/profile` - Update profile (protected)

### Analysis
- `POST /api/analyze` - Analyze text (protected)
- `GET /api/analyze/history` - Get analysis history (protected)

### Health
- `GET /api/health` - Server health check

## 🎨 UI Screenshots

### Login Page
- Animated gradient background with floating orbs
- Glassmorphism card design
- Smooth animations

### Dashboard
- User info with avatar
- Text analysis interface
- Real-time results display
- Color-coded severity indicators

## 🔧 Development

### Frontend Development
```bash
cd frontend
npm run dev
```

### Backend Development
```bash
cd backend
npm run dev  # Uses nodemon for auto-reload
```

### ML Development
```bash
cd ml-models
.\venv\Scripts\activate
python src/train_all.py
```

## 🧪 Testing

### Test Backend API
```bash
# Health check
curl http://localhost:4000/api/health

# Register user
curl -X POST http://localhost:4000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Test User","email":"test@example.com","password":"password123"}'

# Login
curl -X POST http://localhost:4000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'
```

## 🚀 Deployment

### Frontend (Vercel/Netlify)
1. Build: `npm run build`
2. Deploy `dist/` folder
3. Set environment variables

### Backend (Heroku/Railway)
1. Set environment variables
2. Deploy from GitHub
3. Ensure MongoDB Atlas is accessible

### ML API (PythonAnywhere/AWS)
1. Upload trained models
2. Install dependencies
3. Configure Flask app

## 🔒 Security

- Passwords hashed with bcrypt
- JWT tokens for authentication
- MongoDB Atlas with IP whitelisting
- CORS configured
- Environment variables for secrets
- Input validation on all endpoints

## 📝 License

MIT

## 👥 Contributors

Built with ❤️ for safer online communities

---

**Need Help?**
- Backend setup: See `backend/MONGODB_SETUP.md`
- Dataset setup: See `ml-models/DATASET_SETUP.md`
- ML training: See `ml-models/QUICKSTART.md`
