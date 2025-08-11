import os
from typing import Any, Dict
from urllib.parse import quote

from fastapi import FastAPI, Request, Response, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
import httpx

load_dotenv()

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
PORT = int(os.getenv("PORT", "8787"))
GOOGLE_API_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai"

async def verify_api_key(authorization: str = Header(None)):
    if not GOOGLE_API_KEY:
        raise HTTPException(status_code=500, detail="GOOGLE_API_KEY not configured on server")
    
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header required")
    
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Bearer token required")
    
    token = authorization.replace("Bearer ", "")
    if token != GOOGLE_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    return token

def to_gemini_body(body: Dict[str, Any]) -> Dict[str, Any]:
    # Accept either {prompt: "..."} or native {contents: [...]}
    if "contents" in body:
        return body
    prompt = body.get("prompt")
    if isinstance(prompt, str):
        gen_cfg = body.get("generationConfig")
        safety = body.get("safetySettings")
        converted = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        }
        if isinstance(gen_cfg, dict):
            converted["generationConfig"] = gen_cfg
        if isinstance(safety, list):
            converted["safetySettings"] = safety
        return converted
    # Fallback: pass-through
    return body
  
@app.get("/v1/models")
async def list_models_proxy(api_key: str = Depends(verify_api_key)):
    print("---- List_models_proxy ----")
    if not GOOGLE_API_KEY:
        raise HTTPException(status_code=500, detail="Missing GOOGLE_API_KEY")
    url = f"{GOOGLE_API_BASE_URL}/models"
    headers = {"Authorization": f"Bearer {GOOGLE_API_KEY}"}
    async with httpx.AsyncClient(timeout=30, verify=False) as client:
        upstream = await client.get(url, headers=headers)
        print(upstream.content)
    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        media_type=upstream.headers.get("content-type", "application/json"),
    )

@app.post("/v1/chat/completions")
async def gemini_generate(request: Request, api_key: str = Depends(verify_api_key)):
    if not GOOGLE_API_KEY:
        raise HTTPException(status_code=500, detail="Missing GOOGLE_API_KEY")
    raw = await request.json()
    model = raw.get("model") or DEFAULT_MODEL
    payload = to_gemini_body(raw)
    print("---- gemini_generate ---- %s", payload)

    url = f"{GOOGLE_API_BASE_URL}/chat/completions"
    headers = {"Authorization": f"Bearer {GOOGLE_API_KEY}"}
    async with httpx.AsyncClient(timeout=60, verify=False) as client:
        upstream = await client.post(url, json=payload, headers=headers)

    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        media_type=upstream.headers.get("content-type", "application/json"),
    )
  

@app.post("/v1/embeddings")
async def embeddings_proxy(request: Request, api_key: str = Depends(verify_api_key)):
    if not GOOGLE_API_KEY:
        raise HTTPException(status_code=500, detail="Missing GOOGLE_API_KEY")
    raw = await request.json()
    
    url = f"{GOOGLE_API_BASE_URL}/embeddings"
    headers = {"Authorization": f"Bearer {GOOGLE_API_KEY}"}
    async with httpx.AsyncClient(timeout=60, verify=False) as client:
        upstream = await client.post(url, json=raw, headers=headers)

    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        media_type=upstream.headers.get("content-type", "application/json"),
    )

@app.get("/health")
async def health():
    return {"ok": True, "model": DEFAULT_MODEL}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=PORT)