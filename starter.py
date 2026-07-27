"""
For Windows users, you will need to install the Git Bash shell to get this working.
"""

import subprocess

bash = r"C:\Program Files\Git\bin\bash.exe"

subprocess.run([
    "wt",
    "new-tab",
    bash, "-i", "-c", "cd api && bun run start:dev",
    ";",
    "split-pane", "-H",
    bash, "-i", "-c", "cd web && bun run dev",
    ";",
    "split-pane", "-V",
    bash, "-i", "-c", "source .venv/Scripts/activate && uv run python -m application.main --source realsense",
])