#is v3

from threading import Thread

import os
from fastapi import FastAPI, Request, Response, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from instance_info import stream_instance_info

from collections import defaultdict
from typing import List

import file_manager as fm

def ensure_models():
    items = [
        {"group": "A", "url": "https://civitai.com/api/download/models/2477555?type=Model&format=SafeTensor&size=full&fp=fp8&token=8bc22e038d0d48855a6cc581d1db0809", "path": "models/diffusion_models/low_noise1.safetensors"},
        {"group": "B", "url": "https://civitai.com/api/download/models/2477552?type=Model&format=SafeTensor&size=full&fp=fp8&token=8bc22e038d0d48855a6cc581d1db0809", "path": "models/diffusion_models/high_noise1.safetensors"},
        {"group": "A", "url": "https://huggingface.co/NSFW-API/NSFW-Wan-UMT5-XXL/resolve/main/nsfw_wan_umt5-xxl_fp8_scaled.safetensors?download=true", "path": "models/text_encoders/te1_umt5_xxl_fp8_e4m3fn_scaled.safetensors"},
        {"group": "B", "url": "https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/vae/wan_2.1_vae.safetensors", "path": "models/vae/vae1.safetensors"},
    ]

    groups = defaultdict(list)
    for item in items:
        groups[item["group"]].append(item)

    for group_items in groups.values():
        Thread(
            target=fm.download_files,
            args=(group_items,),
            daemon=True  # importante
        ).start()

#ensure_models()

# ===================
# CONFIG
# ===================
API_TOKEN = os.environ.get("API_TOKEN", "changeme")



# ===================
# FastAPI APP
# ===================
app = FastAPI()

# ---- CORS ---- 
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- Auth ----
def verify_token(request: Request):
    auth = request.headers.get("Authorization")
    if auth != f"Bearer {API_TOKEN}":
        raise HTTPException(status_code=401, detail="Unauthorized")

# ===================
# FILE MANAGER API
# ===================
@app.get("/list")
def list_files(path: str = ".", _=Depends(verify_token)):
    return fm.list_files(path)

@app.post("/move")
async def move(data: dict, _=Depends(verify_token)):
    fm.move_file(data["src"], data["dst"])
    return {"ok": True}

@app.post("/download")
async def download(
    items: List[dict],
    _=Depends(verify_token)
):
    groups = defaultdict(list)
    for item in items:
        groups[item["group"]].append(item)

    for group_items in groups.values():
        Thread(
            target=fm.download_files,
            args=(group_items,),
            daemon=True
        ).start()

    return {"ok": True, "groups": len(groups)}

@app.get("/files/{file_path:path}")
def serve_file(file_path: str):
    full_path = fm.safe_path(file_path)
    return FileResponse(full_path)

# ===================
# OUTPUT LIST
# ===================
@app.get("/output")
def list_output():
    path = "./ComfyUI/output"
    return os.listdir(path) if os.path.exists(path) else []

# ===================
# INSTANCE INFO (SSE)
# ===================
@app.get("/instance")
def instance_info():
    return stream_instance_info()

