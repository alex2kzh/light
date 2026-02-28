import os
import shutil
import requests
import threading
 

BASE_DIR = os.path.abspath("./ComfyUI")

def safe_path(rel_path: str) -> str:
    path = os.path.abspath(os.path.join(BASE_DIR, rel_path))
    if not path.startswith(BASE_DIR):
        raise ValueError("Ruta no permitida")
    return path

def list_files(rel_path="."):
    path = safe_path(rel_path)

    items = []
    for name in os.listdir(path):
        full = os.path.join(path, name)
        items.append({
            "name": name,
            "type": "dir" if os.path.isdir(full) else "file"
        })

    return items


def move_file(src, dst):
    src_p = safe_path(src)
    dst_p = safe_path(dst)
    os.makedirs(os.path.dirname(dst_p), exist_ok=True)
    shutil.move(src_p, dst_p)




HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
    "Accept": "*/*",
}

def download_files(items):
    for item in items:
        _download_file(item["url"], item["path"])

def _download_file(url, rel_path):
    path = safe_path(rel_path)
    os.makedirs(os.path.dirname(path), exist_ok=True)

    with requests.get(
        url,
        headers=HEADERS,
        stream=True,
        timeout=120,
        allow_redirects=True
    ) as r:
        r.raise_for_status()
        with open(path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
