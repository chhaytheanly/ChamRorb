#!/usr/bin/env bash

set -e

echo "================================================================"
echo "                 Installing uv runtime..."
echo "================================================================"

case "$OSTYPE" in
    linux-gnu*)
        echo "Installing uv runtime for Linux..."
        curl -LsSf https://astral.sh/uv/install.sh | sh

        export PATH="$HOME/.local/bin:$PATH"
        ;;

    msys*|cygwin*|win32*)
        echo "Installing uv runtime for Windows..."
        powershell -ExecutionPolicy ByPass -c \
            "irm https://astral.sh/uv/install.ps1 | iex"

        export PATH="$HOME/.local/bin:$PATH"
        ;;

    *)
        echo "Unsupported operating system: $OSTYPE"
        exit 1
        ;;
esac

if ! command -v uv >/dev/null 2>&1; then
    echo "Error: uv was installed but could not be found in PATH."
    echo "Please restart your terminal and run this script again."
    exit 1
fi

echo "==== uv version: ===="
uv --version

echo "================================================================"
echo "              Setting up virtual environment...                 "
echo "================================================================"

uv sync

echo "================================================================"
echo "                  Setup completed!"
echo "================================================================"

echo "Virtual environment created at:"
echo "  .venv"

echo
echo "You can run Python with:"
echo "  uv run python"

echo
echo "To activate manually:"
case "$OSTYPE" in
    linux-gnu*)
        echo "  source .venv/bin/activate"
        ;;

    msys*|cygwin*|win32*)
        echo "  .venv/Scripts/activate"
        ;;
esac

echo "================================================================="
echo "                    Installing the Models...                     "
echo "================================================================="

uv run downloader.py

echo " Download completed! "

echo "================================================================="
echo "                    Starting the System ...                      "
echo "================================================================="

case "$OSTYPE" in
    linux-gnu*)
        uv run tmux.py
        ;;

    msys*|cygwin*|win32*)
        uv run starter.py
        ;;
esac