from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import auth, upload
from app.routes import charts          # ← ADD THIS
from dotenv import load_dotenv
from app.db import engine, Base
from app import models

load_dotenv()
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Carbon Analyser API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(auth.router,   prefix="/auth",   tags=["Auth"])
app.include_router(upload.router, prefix="/upload", tags=["Upload"])
app.include_router(charts.router)  # ← ADD THIS (prefix already set inside)

@app.get("/api")
def root():
    return {"message": "Carbon Analyser API running!"}