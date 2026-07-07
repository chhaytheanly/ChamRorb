.PHONY: help py server dev all ts

help:
	@echo "Available commands:"
	@echo "  make py      - Run Python ML's Engine"
	@echo "  make server  - Start the API server"
	@echo "  make dev     - Run the localhost development Web dashboard"
	@echo "  make all     - Run all tasks"
	@echo "  make ts      - Run TypeScript tasks"


py: 
	@uv run python main.py

server:
	@cd api && \
	bun run src/server.ts

web:
	@cd web && \
	bun run dev
