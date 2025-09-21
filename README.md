# Career Starter 🚀

A modern web application to help users discover career paths, get personalized recommendations, and find job opportunities with **smart skill matching** and **personalized learning suggestions**.

## ✨ Key Features

- **🎯 Smart Skill Matching**: Case-insensitive skill matching for accurate career recommendations
- **💡 Personalized Learning Plans**: Get specific skill suggestions and learning resources for any career path
- **🎨 Beautiful UI**: Modern design with animations, gradients, and responsive layout
- **👤 Profile Management**: Easy-to-use profile creation with skill tracking
- **📊 Progress Tracking**: Real-time statistics and achievement system
- **🔐 Secure Authentication**: JWT-based login system with password hashing
- **📱 Responsive Design**: Works perfectly on desktop, tablet, and mobile

## 🚀 Quick Start

### Option 1: One-Click Windows Setup (Easiest)
1. **Double-click `start_career_starter.bat`**
2. The script will automatically:
   - Create virtual environment
   - Install all dependencies
   - Start the backend server
   - Open the frontend in your browser

### Option 2: Manual Setup
1. **Create virtual environment:**
   ```bash
   python -m venv venv
   ```

2. **Activate virtual environment:**
   ```bash
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the backend:**
   ```bash
   python main.py
   ```

5. **Open `index.html` in your web browser**

## 🎯 How It Works

1. **Create Profile**: Add your skills, experience level, and interests
2. **Get Recommendations**: View personalized career matches with percentage scores
3. **Skill Development**: Click "Get Skill Suggestions" to see:
   - Missing skills you need to develop
   - Step-by-step learning suggestions
   - Specific learning resources and courses
   - Option to add missing skills to your profile

## 🛠 Technology Stack

### Backend
- **FastAPI**: Modern Python web framework with automatic API documentation
- **SQLAlchemy**: SQL toolkit and ORM for database operations
- **SQLite**: Lightweight database (perfect for development and small deployments)
- **JWT**: JSON Web Token authentication with 30-minute expiration
- **Pydantic**: Data validation and serialization
- **Passlib**: Secure password hashing with bcrypt

### Frontend
- **Vanilla HTML/CSS/JavaScript**: No build tools required, runs anywhere
- **Modern CSS**: Flexbox, Grid, animations, and responsive design
- **Google Fonts**: Professional Inter font family
- **Progressive Enhancement**: Works without JavaScript for basic functionality

## 📡 API Endpoints

### Authentication
- `POST /auth/register` - Register a new user
- `POST /auth/login` - Login with email and password

### Profile Management
- `GET /profile` - Get user profile (requires authentication)
- `POST /profile` - Save user profile (requires authentication)

### Career Recommendations
- `GET /careers` - Get all available careers
- `GET /careers/recommend` - Get personalized recommendations (requires authentication)
- `GET /careers/{career_id}/skill-suggestions` - Get skill development plan for specific career

### Job Listings
- `GET /jobs` - Get mock job listings

## 🎓 Career Paths Included

- **Software Engineer**: Python, JavaScript, SQL, Git, Problem Solving
- **Data Scientist**: Python, R, Statistics, Machine Learning, SQL
- **UX Designer**: Figma, User Research, Prototyping, Design Thinking
- **Digital Marketer**: SEO, Social Media, Analytics, Content Creation
- **Product Manager**: Strategy, Communication, Analytics, Leadership
- **DevOps Engineer**: Docker, Kubernetes, AWS, CI/CD, Linux

## 🔧 Development

### Backend Development
- Server runs on `http://localhost:8000`
- Interactive API docs at `http://localhost:8000/docs`
- Database file: `career_starter.db` (auto-created)

### Frontend Development
- Pure HTML/CSS/JavaScript - no build process required
- All styles in `styles.css`
- All functionality in `script.js`
- Responsive design for all screen sizes

## 🔒 Security Features

- **Password Hashing**: bcrypt with salt rounds
- **JWT Authentication**: Secure token-based authentication
- **CORS Protection**: Configurable cross-origin resource sharing
- **Input Validation**: Pydantic models for data validation
- **SQL Injection Protection**: SQLAlchemy ORM prevents SQL injection

## 🌐 Browser Compatibility

- ✅ Chrome (recommended)
- ✅ Firefox
- ✅ Safari
- ✅ Edge
- ✅ Mobile browsers

## 🐛 Troubleshooting

### Common Issues

1. **Backend won't start**: Ensure Python 3.8+ is installed and virtual environment is activated
2. **CORS errors**: Make sure backend is running on `http://localhost:8000`
3. **Database errors**: Delete `career_starter.db` to reset the database
4. **Authentication issues**: Clear browser localStorage and try again
5. **Import errors**: Make sure all dependencies are installed in the virtual environment

### Reset Application
To completely reset the application:
1. Stop the backend server (Ctrl+C)
2. Delete `career_starter.db`
3. Clear browser localStorage
4. Restart the backend

## 📁 Project Structure

```
career_starter/
├── main.py                 # FastAPI backend application
├── index.html             # Main frontend page
├── script.js              # Frontend JavaScript functionality
├── styles.css             # Frontend styling
├── requirements.txt       # Python dependencies
├── start_career_starter.bat # Windows one-click launcher
├── README.md              # This file
├── .gitignore             # Git ignore rules
└── venv/                  # Virtual environment (created automatically)
```

## 🚀 Deployment

### Local Development
- Use the provided batch file or manual setup
- Database is automatically created and populated with sample data

### Production Deployment
1. Change `SECRET_KEY` in `main.py`
2. Configure proper CORS origins
3. Use a production database (PostgreSQL recommended)
4. Set up proper logging and monitoring
5. Use a reverse proxy (nginx) for serving static files

## 📄 License

This project is for educational purposes. Feel free to use, modify, and distribute as needed.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

If you encounter any issues or have questions:
1. Check the troubleshooting section above
2. Review the API documentation at `http://localhost:8000/docs`
3. Check the browser console for JavaScript errors
4. Ensure all dependencies are properly installed
