from fastapi import FastAPI, HTTPException, Depends, status  # pyright: ignore[reportMissingImports]
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials  # pyright: ignore[reportMissingImports]
from fastapi.middleware.cors import CORSMiddleware  # pyright: ignore[reportMissingImports]
from sqlalchemy import create_engine, Column, Integer, String, Text, Float  # pyright: ignore[reportMissingImports]
from sqlalchemy.orm import declarative_base  # pyright: ignore[reportMissingImports]
from sqlalchemy.orm import sessionmaker, Session  # pyright: ignore[reportMissingImports]
from pydantic import BaseModel  # pyright: ignore[reportMissingImports]
from passlib.context import CryptContext  # pyright: ignore[reportMissingModuleSource]
from jose import JWTError, jwt  # pyright: ignore[reportMissingModuleSource]
from datetime import datetime, timedelta
import os
import json

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app):
    try:
        init_sample_data()
    except Exception as e:
        print("Startup seed error:", e)
    yield



# Database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./career_starter.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Security setup
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# Database Models
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    created_at = Column(String, default=lambda: datetime.now(timezone.utc).isoformat())

class Profile(Base):
    __tablename__ = "profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    name = Column(String)
    skills = Column(Text)  # JSON string
    experience_level = Column(String)
    interests = Column(Text)  # JSON string
    updated_at = Column(String, default=lambda: datetime.now(timezone.utc).isoformat())

class Career(Base):
    __tablename__ = "careers"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(Text)
    required_skills = Column(Text)  # JSON string
    steps = Column(Text)  # JSON string
    apply_link = Column(String)

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic models
class UserCreate(BaseModel):
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class ProfileCreate(BaseModel):
    name: str
    skills: list[str]
    experience_level: str
    interests: list[str]

class ProfileResponse(BaseModel):
    name: str
    skills: list[str]
    experience_level: str
    interests: list[str]

class CareerResponse(BaseModel):
    id: int
    title: str
    description: str
    required_skills: list[str]
    steps: list[str]
    apply_link: str

class JobResponse(BaseModel):
    id: int
    company: str
    title: str
    location: str
    salary: str
    description: str
    apply_link: str

class RecommendationResponse(BaseModel):
    career: CareerResponse
    match_percentage: float
    missing_skills: list[str]

class SkillSuggestionResponse(BaseModel):
    career_title: str
    missing_skills: list[str]
    skill_suggestions: list[str]
    learning_resources: list[str]

# FastAPI app
app = FastAPI(title="Career Starter API", version="1.0.0", lifespan=lifespan)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Dependency to get current user
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception
    return user

# Utility functions
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def safe_json_loads(json_string, default=None):
    """Safely parse JSON string with fallback to default value"""
    if json_string in (None, ""):
        return default or []
    if isinstance(json_string, (list, dict)):
        return json_string
    try:
        return json.loads(json_string)
    except (json.JSONDecodeError, TypeError, ValueError):
        return default or []

def calculate_match_percentage(user_skills, career_skills):
    if not career_skills:
        return 0
    
    # Convert all skills to lowercase for case-insensitive matching
    user_skills_lower = [skill.lower().strip() for skill in user_skills]
    career_skills_lower = [skill.lower().strip() for skill in career_skills]
    
    common_skills = set(user_skills_lower) & set(career_skills_lower)
    return len(common_skills) / len(career_skills_lower) * 100

# Initialize sample data
def init_sample_data():
    db = SessionLocal()
    
    # Check if careers already exist
    if db.query(Career).count() == 0:
        sample_careers = [
            Career(
                title="Software Engineer",
                description="Develop and maintain software applications",
                required_skills='["Python", "JavaScript", "SQL", "Git", "Problem Solving"]',
                steps='["Learn programming fundamentals", "Build projects", "Apply for internships", "Get certified"]',
                apply_link="https://example.com/apply/software-engineer"
            ),
            Career(
                title="Data Scientist",
                description="Analyze data to help organizations make informed decisions",
                required_skills='["Python", "R", "Statistics", "Machine Learning", "SQL"]',
                steps='["Learn statistics and programming", "Work on data projects", "Build portfolio", "Apply for positions"]',
                apply_link="https://example.com/apply/data-scientist"
            ),
            Career(
                title="UX Designer",
                description="Design user experiences for digital products",
                required_skills='["Figma", "User Research", "Prototyping", "Design Thinking", "Communication"]',
                steps='["Learn design principles", "Practice with tools", "Build portfolio", "Get user feedback"]',
                apply_link="https://example.com/apply/ux-designer"
            ),
            Career(
                title="Digital Marketer",
                description="Promote products and services through digital channels",
                required_skills='["SEO", "Social Media", "Analytics", "Content Creation", "Strategy"]',
                steps='["Learn marketing fundamentals", "Practice with campaigns", "Get certified", "Build network"]',
                apply_link="https://example.com/apply/digital-marketer"
            ),
            Career(
                title="Product Manager",
                description="Lead product development from conception to launch",
                required_skills='["Strategy", "Communication", "Analytics", "Leadership", "Technical Understanding"]',
                steps='["Learn product management", "Work on projects", "Build network", "Get experience"]',
                apply_link="https://example.com/apply/product-manager"
            ),
            Career(
                title="DevOps Engineer",
                description="Bridge development and operations teams",
                required_skills='["Docker", "Kubernetes", "AWS", "CI/CD", "Linux"]',
                steps='["Learn cloud platforms", "Practice automation", "Get certified", "Build projects"]',
                apply_link="https://example.com/apply/devops-engineer"
            )
        ]
        
        for career in sample_careers:
            db.add(career)
        
        db.commit()
    
    db.close()

# Initialize sample data on startup
init_sample_data()

# API Routes
@app.post("/auth/register")
async def register(user: UserCreate, db: Session = Depends(get_db)):
    # Check if user already exists
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    hashed_password = get_password_hash(user.password)
    db_user = User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub": user.email}, expires_delta=access_token_expires)
    
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/auth/login")
async def login(user: UserLogin, db: Session = Depends(get_db)):
    # Authenticate user
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub": user.email}, expires_delta=access_token_expires)
    
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/profile", response_model=ProfileResponse)
async def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    return ProfileResponse(
        name=profile.name,
        skills=safe_json_loads(profile.skills) if profile.skills else [],
        experience_level=profile.experience_level,
        interests=safe_json_loads(profile.interests) if profile.interests else []
    )

@app.post("/profile")
async def save_profile(profile: ProfileCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Check if profile exists
    existing_profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    
    if existing_profile:
        # Update existing profile
        existing_profile.name = profile.name
        existing_profile.skills = json.dumps(profile.skills)
        existing_profile.experience_level = profile.experience_level
        existing_profile.interests = json.dumps(profile.interests)
        existing_profile.updated_at = datetime.utcnow().isoformat()
    else:
        # Create new profile
        new_profile = Profile(
            user_id=current_user.id,
            name=profile.name,
            skills=json.dumps(profile.skills),
            experience_level=profile.experience_level,
            interests=json.dumps(profile.interests)
        )
        db.add(new_profile)
    
    db.commit()
    return {"message": "Profile saved successfully"}

@app.get("/careers", response_model=list[CareerResponse])
async def get_careers(db: Session = Depends(get_db)):
    careers = db.query(Career).all()
    return [
        CareerResponse(
            id=career.id,
            title=career.title,
            description=career.description,
            required_skills=safe_json_loads(career.required_skills) if career.required_skills else [],
            steps=safe_json_loads(career.steps) if career.steps else [],
            apply_link=career.apply_link
        )
        for career in careers
    ]

@app.get("/careers/recommend", response_model=list[RecommendationResponse])
async def get_recommendations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Get user profile
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    user_skills = safe_json_loads(profile.skills) if profile.skills else []
    
    # Get all careers
    careers = db.query(Career).all()
    recommendations = []
    
    for career in careers:
        career_skills = safe_json_loads(career.required_skills) if career.required_skills else []
        match_percentage = calculate_match_percentage(user_skills, career_skills)
        
        # Case-insensitive missing skills calculation
        user_skills_lower = [skill.lower().strip() for skill in user_skills]
        career_skills_lower = [skill.lower().strip() for skill in career_skills]
        
        # Find missing skills (case-insensitive)
        missing_skills_lower = set(career_skills_lower) - set(user_skills_lower)
        
        # Convert back to original case for display
        missing_skills = []
        for missing_skill_lower in missing_skills_lower:
            # Find the original case version from career_skills
            for original_skill in career_skills:
                if original_skill.lower().strip() == missing_skill_lower:
                    missing_skills.append(original_skill)
                    break
        
        recommendations.append(RecommendationResponse(
            career=CareerResponse(
                id=career.id,
                title=career.title,
                description=career.description,
                required_skills=career_skills,
                steps=safe_json_loads(career.steps) if career.steps else [],
                apply_link=career.apply_link
            ),
            match_percentage=round(match_percentage, 1),
            missing_skills=missing_skills
        ))
    
    # Sort by match percentage (highest first)
    recommendations.sort(key=lambda x: x.match_percentage, reverse=True)
    return recommendations

@app.get("/jobs", response_model=list[JobResponse])
async def get_jobs():
    # Mock job data
    mock_jobs = [
        JobResponse(
            id=1,
            company="TechCorp",
            title="Junior Software Developer",
            location="San Francisco, CA",
            salary="$70,000 - $90,000",
            description="Join our team to build innovative web applications using modern technologies.",
            apply_link="https://example.com/jobs/1"
        ),
        JobResponse(
            id=2,
            company="DataFlow Inc",
            title="Data Analyst",
            location="New York, NY",
            salary="$60,000 - $80,000",
            description="Analyze large datasets to provide insights for business decisions.",
            apply_link="https://example.com/jobs/2"
        ),
        JobResponse(
            id=3,
            company="DesignStudio",
            title="UI/UX Designer",
            location="Austin, TX",
            salary="$65,000 - $85,000",
            description="Create beautiful and intuitive user interfaces for our products.",
            apply_link="https://example.com/jobs/3"
        ),
        JobResponse(
            id=4,
            company="MarketingPro",
            title="Digital Marketing Specialist",
            location="Chicago, IL",
            salary="$55,000 - $75,000",
            description="Develop and execute digital marketing campaigns across multiple channels.",
            apply_link="https://example.com/jobs/4"
        ),
        JobResponse(
            id=5,
            company="ProductCo",
            title="Product Manager",
            location="Seattle, WA",
            salary="$90,000 - $120,000",
            description="Lead product development from ideation to launch.",
            apply_link="https://example.com/jobs/5"
        ),
        JobResponse(
            id=6,
            company="CloudTech",
            title="DevOps Engineer",
            location="Denver, CO",
            salary="$80,000 - $110,000",
            description="Manage cloud infrastructure and deployment pipelines.",
            apply_link="https://example.com/jobs/6"
        )
    ]
    return mock_jobs

@app.get("/careers/{career_id}/skill-suggestions", response_model=SkillSuggestionResponse)
async def get_skill_suggestions(career_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Get career
    career = db.query(Career).filter(Career.id == career_id).first()
    if not career:
        raise HTTPException(status_code=404, detail="Career not found")
    
    # Get user profile
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    user_skills = safe_json_loads(profile.skills) if profile.skills else []
    career_skills = safe_json_loads(career.required_skills) if career.required_skills else []
    
    # Case-insensitive missing skills calculation
    user_skills_lower = [skill.lower().strip() for skill in user_skills]
    career_skills_lower = [skill.lower().strip() for skill in career_skills]
    
    # Find missing skills (case-insensitive)
    missing_skills_lower = set(career_skills_lower) - set(user_skills_lower)
    
    # Convert back to original case for display
    missing_skills = []
    for missing_skill_lower in missing_skills_lower:
        # Find the original case version from career_skills
        for original_skill in career_skills:
            if original_skill.lower().strip() == missing_skill_lower:
                missing_skills.append(original_skill)
                break
    
    # Generate skill suggestions based on career
    skill_suggestions = []
    learning_resources = []
    
    if career.title.lower() == "software engineer":
        skill_suggestions = [
            "Start with Python basics - it's beginner-friendly",
            "Learn JavaScript for web development",
            "Practice with Git version control",
            "Build small projects to apply your skills",
            "Join coding communities like GitHub"
        ]
        learning_resources = [
            "FreeCodeCamp - Free coding tutorials",
            "Codecademy - Interactive coding lessons",
            "GitHub - Practice with real projects",
            "Stack Overflow - Get help from developers",
            "LeetCode - Practice coding problems"
        ]
    elif career.title.lower() == "data scientist":
        skill_suggestions = [
            "Learn Python for data analysis",
            "Study statistics and mathematics",
            "Practice with datasets on Kaggle",
            "Learn machine learning basics",
            "Master data visualization tools"
        ]
        learning_resources = [
            "Kaggle Learn - Free data science courses",
            "Coursera - Statistics and ML courses",
            "Python.org - Official Python tutorials",
            "Tableau Public - Data visualization",
            "Towards Data Science - Articles and tutorials"
        ]
    elif career.title.lower() == "ux designer":
        skill_suggestions = [
            "Learn design principles and user research",
            "Master Figma for prototyping",
            "Study user psychology and behavior",
            "Practice with real design challenges",
            "Build a portfolio of design projects"
        ]
        learning_resources = [
            "Figma - Free design tool and tutorials",
            "UX Mastery - Design principles",
            "UserTesting - User research platform",
            "Behance - Design inspiration",
            "Google Design - Material Design guidelines"
        ]
    elif career.title.lower() == "digital marketer":
        skill_suggestions = [
            "Learn SEO and content marketing",
            "Master social media platforms",
            "Study analytics and data interpretation",
            "Practice with marketing campaigns",
            "Build your personal brand online"
        ]
        learning_resources = [
            "Google Digital Garage - Free marketing courses",
            "HubSpot Academy - Marketing certifications",
            "Facebook Blueprint - Social media marketing",
            "Google Analytics Academy - Web analytics",
            "LinkedIn Learning - Professional skills"
        ]
    elif career.title.lower() == "product manager":
        skill_suggestions = [
            "Learn product strategy and roadmapping",
            "Develop communication and leadership skills",
            "Study user research and analytics",
            "Practice with product management tools",
            "Build experience with cross-functional teams"
        ]
        learning_resources = [
            "Product School - PM courses and certifications",
            "Mind the Product - PM community",
            "ProductPlan - Roadmapping tools",
            "Atlassian - Project management tools",
            "Harvard Business Review - Leadership articles"
        ]
    elif career.title.lower() == "devops engineer":
        skill_suggestions = [
            "Learn cloud platforms (AWS, Azure, GCP)",
            "Master containerization with Docker",
            "Study CI/CD pipelines and automation",
            "Practice with Linux and command line",
            "Learn infrastructure as code"
        ]
        learning_resources = [
            "AWS Training - Cloud computing courses",
            "Docker Documentation - Container tutorials",
            "Linux Academy - Linux and DevOps",
            "Terraform - Infrastructure automation",
            "Kubernetes.io - Container orchestration"
        ]
    else:
        # Generic suggestions for any career
        skill_suggestions = [
            "Research the industry and job requirements",
            "Take online courses in relevant skills",
            "Practice with hands-on projects",
            "Network with professionals in the field",
            "Build a portfolio showcasing your work"
        ]
        learning_resources = [
            "Coursera - Online courses from universities",
            "LinkedIn Learning - Professional development",
            "Udemy - Skill-based courses",
            "YouTube - Free tutorials and guides",
            "Industry blogs and publications"
        ]
    
    return SkillSuggestionResponse(
        career_title=career.title,
        missing_skills=missing_skills,
        skill_suggestions=skill_suggestions,
        learning_resources=learning_resources
    )


@app.get("/health")
def health():
    return {"ok": True, "service": "Career Starter API"}

# (removed deprecated on_event startup; replaced with lifespan)
if __name__ == "__main__":
    import uvicorn  # pyright: ignore[reportMissingImports]
    uvicorn.run(app, host="0.0.0.0", port=8000)

