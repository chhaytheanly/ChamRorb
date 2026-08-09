import subprocess

cmd = """
tmux new-session -d -s Cham-Rorb '
cd api && bun run start:dev
'

tmux split-window -h -t Cham-Rorb '
cd web && bun run dev
'

tmux split-window -v -t Cham-Rorb '
source .venv/bin/activate &&
uv run python -m application.main --source realsense
'

tmux select-layout -t Cham-Rorb tiled
tmux attach -t Cham-Rorb
"""

subprocess.run(["bash", "-c", cmd])