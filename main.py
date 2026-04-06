from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db.database import engine
from app.db import models
from dotenv import load_dotenv

# Routers
from app.routers import sessions, resume, chat, company, admin_jobs, admin_sessions, admin_user, admin_dashboard

load_dotenv()

# Create DB tables on startup
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(admin_jobs.router)
app.include_router(admin_sessions.router)
app.include_router(admin_user.router)
app.include_router(sessions.router)
app.include_router(resume.router)
app.include_router(chat.router)
app.include_router(company.router)
app.include_router(admin_dashboard.router)

@app.get("/")
async def root():
    return {"message": "EnderIT Backend Running"}           