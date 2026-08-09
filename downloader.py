#!/usr/bin/env python3
# downloader.py

import os
import sys
import requests
from pathlib import Path
from dotenv import load_dotenv
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).resolve().parent))
from src.utils.logger import setup_logger


logger = setup_logger("Engine Brain")
load_dotenv()

REPO = "chhaytheanly/PyFarm-Jetson"  
MODEL_DIR = Path("models")
EXTENSIONS = (".pth", ".pt", ".onnx", ".h5", ".pb", ".bin")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "latest"

    MODEL_DIR.mkdir(exist_ok=True)

    if tag == "latest":
        url = f"https://api.github.com/repos/{REPO}/releases/latest"
    else:
        url = f"https://api.github.com/repos/{REPO}/releases/tags/{tag}"

    headers = {"Accept": "application/vnd.github+json"}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    print(f"Fetching release info from {url} ...")
    resp = requests.get(url, headers=headers)
    
    if resp.status_code == 404:
        print(f"Error 404: Repository '{REPO}' or release tag '{tag}' not found.")
        print("Make sure REPO is formatted as 'owner/repo' and that you have access.")
        sys.exit(1)

    resp.raise_for_status()
    data = resp.json()

    assets = data.get("assets", [])
    model_assets = [a for a in assets if a["name"].lower().endswith(EXTENSIONS)]
    print(f"Found {len(model_assets)} model assets in release '{tag}'")

    if not model_assets:
        print(f"No model assets matching {EXTENSIONS} found in release '{tag}'")
        sys.exit(1)

    for asset in model_assets:
        name = asset["name"]
        
        model_path = MODEL_DIR / name
        if model_path.exists():
            logger.info(f" [INFO] {name} already exists, skipping download.")
            continue
        
        download_url = asset["url"]
        download_headers = headers.copy()
        download_headers["Accept"] = "application/octet-stream"

        r = requests.get(download_url, headers=download_headers, stream=True)
        r.raise_for_status()

        total_size = int(r.headers.get('content-length', 0))
        progress_bar = tqdm(total=total_size, unit='B', unit_scale=True, unit_divisor=1024, desc=name)

        logger.info(f" [INFO] Downloading {name}")

        with open(MODEL_DIR / name, "wb") as f:

            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    progress_bar.update(len(chunk))
        progress_bar.close()

        logger.info(f" [Successfully Downloaded] {name} saved")

if __name__ == "__main__":
    main()