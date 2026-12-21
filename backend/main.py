import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

from auth import router as auth_router  # noqa: E402  (needs the .env values loaded first)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("Variables SUPABASE_URL ou SUPABASE_KEY manquantes dans .env")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

app = FastAPI(title="Backend Projet Andassa Tohna")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)

class ItemCreate(BaseModel):
    content: str

@app.get("/api/items")
def read_items():
    try:
        response = supabase.table("test_items").select("*").order("id", desc=True).execute()
        return {"status": "ok", "items": response.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/items")
def create_item(item: ItemCreate):
    try:
        response = supabase.table("test_items").insert({"content": item.content}).execute()
        return {"status": "ok", "inserted": response.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))