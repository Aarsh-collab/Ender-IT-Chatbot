from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.database import engine
from app.db import models

# Routers
from app.routers import sessions, resume, chat, company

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
app.include_router(sessions.router)
app.include_router(resume.router)
app.include_router(chat.router)
app.include_router(company.router)

@app.get("/")
async def root():
    return {"message": "EnderIT Backend Running"}           