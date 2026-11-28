import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.cleaner import clean_claim
from app.language_detector import detect_language
from app.translator import translate_to_english

# Initialize the FastAPI application
app = FastAPI(title="Truth Tracker Backend")

# Read comma-separated allowed origins from environment or fall back to local defaults
allowed_origins_env = os.getenv("ALLOWED_ORIGINS", "")
allowed_origins = [
    origin.strip()
    for origin in allowed_origins_env.split(",")
    if origin.strip()
] or [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

# Configure CORS middleware so frontend origins can safely call the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,       # Allow cookies/auth credentials
    allow_methods=["*"],          # Allow all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],          # Allow all request headers
)


class ClaimInput(BaseModel):
    """Schema validating that POST /ingest receives a string `claim`."""
    claim: str


@app.get("/")
def home():
    """Health-check endpoint confirming the backend server is running."""
    return {"message": "FastAPI is running!"}


@app.post("/ingest")
def ingest_claim(data: ClaimInput):
    """Clean, detect language, and (when needed) translate an incoming claim to English."""
    # 1. Remove URLs, extra whitespace, and unwanted symbols
    cleaned = clean_claim(data.claim)

    # 2. Detect whether the cleaned claim is English, Urdu, or Roman Urdu
    language = detect_language(cleaned)

    translated = None
    translation_warning = None

    # 3. Translate non-English claims while catching errors so the API never crashes
    if language in ("Urdu", "Roman Urdu"):
        try:
            translated = translate_to_english(cleaned, language)
        except Exception as exc:
            translation_warning = str(exc)

    # 4. Return structured output for downstream components / frontend
    return {
        "original_claim": data.claim,
        "cleaned_claim": cleaned,
        "detected_language": language,
        "translated_claim": translated,
        "translation_warning": translation_warning,
    }