import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

from auth import FRONTEND_URL, router as auth_router  # noqa: E402  (needs the .env values loaded first)

if not os.getenv("SUPABASE_URL") or not os.getenv("SUPABASE_KEY"):
    raise RuntimeError("SUPABASE_URL or SUPABASE_KEY is missing in the .env file")

app = FastAPI(title="Andassa Tohna API")

# Only our own website may call the API from a browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL],
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth_router)


@app.get("/api/health", tags=["health"])
def health():
    return {"status": "ok"}
