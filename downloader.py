#!/usr/bin/env python3
# scripts/download_models.py

import os
import sys
import requests
import json
from pathlib import Path

REPO = "chhaytheanly/PyFarm-Jetson"   
MODEL_DIR = Path("models")
EXTENSIONS = (".pth", ".pt", ".onnx", ".h5", ".pb", ".bin")

def main():

    tag = sys.argv[1] if len(sys.argv) > 1 else "latest"

    MODEL_DIR.mkdir(exist_ok=True)

    if tag == "latest":
        url = f"https://api.github.com/repos/{REPO}/releases/latest"
    else:
        url = f"https://api.github.com/repos/{REPO}/releases/tags/{tag}"

    resp = requests.get(url)
    resp.raise_for_status()
    data = resp.json()

    assets = data.get("assets", [])
    model_assets = [a for a in assets if a["name"].lower().endswith(EXTENSIONS)]

    if not model_assets:
        print(f" No model assets found in release '{tag}'")
        sys.exit(1)

    for asset in model_assets:
        name = asset["name"]
        download_url = asset["browser_download_url"]
        print(f" ===========>>> Downloading {name}")
        r = requests.get(download_url, stream=True)
        r.raise_for_status()
        with open(MODEL_DIR / name, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f" ===========>>> {name} saved")

if __name__ == "__main__":
    main()