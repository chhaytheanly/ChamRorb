import subprocess

cmd = """
tmux new-session -d -s ai-assistant '
cd api && bun run start:dev
'

tmux split-window -h -t ai-assistant '
cd web && bun run dev
'

tmux split-window -v -t ai-assistant '
source .venv/bin/activate &&
uv run python main.py --source realsense
'

tmux select-layout -t ai-assistant tiled
tmux attach -t ai-assistant
"""

subprocess.run(["bash", "-c", cmd])