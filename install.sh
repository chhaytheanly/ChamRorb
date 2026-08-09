#!/usr/bin/env bash

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' 

print_header() {
    echo -e "\n${BLUE}${BOLD}================================================================${NC}"
    printf "${BLUE}${BOLD} %-60s ${NC}\n" "$1"
    echo -e "${BLUE}${BOLD}================================================================${NC}"
}

print_info()    { echo -e "${CYAN}[INFO]${NC} $1"; }
print_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
print_error()   { echo -e "${RED}[ERROR]${NC} $1"; }

print_header "Setting up Docker for the database and the API..."

if ! command -v docker >/dev/null 2>&1; then
    print_warning "Docker is not installed."

    read -p "$(echo -e ${CYAN}"Do you want to install Docker and Docker Compose now? [y/N]: "${NC})" install_choice
 
    if [[ "$install_choice" =~ ^[Yy]$ ]]; then
        case "$OSTYPE" in
            linux-gnu*)
                print_info "Downloading and running the official Docker install script..."
                curl -fsSL https://get.docker.com -o get-docker.sh
                sudo sh get-docker.sh
                rm get-docker.sh
                
                print_info "Adding $USER to the 'docker' group to run commands without sudo..."
                sudo usermod -aG docker $USER
                print_warning "Group changes applied. If Docker commands fail, you may need to restart the terminal or log out/in."
                ;;
            *)
                print_error "Auto-install is only supported on Linux. Please install Docker manually."
                exit 1
                ;;
        esac
    else
        print_error "Docker is required to continue. Exiting."
        exit 1
    fi
fi

print_info "Starting Docker containers..."

if docker compose up -d; then
    print_success "Docker containers are up and running."
else
    print_error "Failed to start Docker containers. Check your docker-compose.yml file."
    exit 1
fi

print_header "Installing uv runtime..."

if command -v uv >/dev/null 2>&1; then
    print_success "uv is already installed. Skipping installation."
else
    print_warning "uv is not installed. Installing..."
    case "$OSTYPE" in
    linux-gnu*)
        print_info "Installing uv runtime for Linux..."
        curl -LsSf https://astral.sh/uv/install.sh | sh
        export PATH="$HOME/.local/bin:$PATH"
        ;;

    msys*|cygwin*|win32*)
        print_info "Installing uv runtime for Windows..."
        powershell -ExecutionPolicy ByPass -c \
            "irm https://astral.sh/uv/install.ps1 | iex"
        export PATH="$HOME/.local/bin:$PATH"
        ;;

    *)
        print_error "Unsupported operating system: $OSTYPE"
        exit 1
        ;;
    esac
fi

if ! command -v uv >/dev/null 2>&1; then
    print_error "uv was installed but could not be found in PATH."
    print_error "Please restart your terminal and run this script again."
    exit 1
fi

print_info "Using uv version: $(uv --version)"


print_header "Setting up virtual environment..."
print_info "Running uv sync..."
uv sync


print_header "Setup Completed"
print_success "Virtual environment created at: ${BOLD}.venv${NC}"

echo -e "\n${CYAN}You can run Python with:${NC}"
echo -e "  ${BOLD}uv run python${NC}\n"

echo -e "${CYAN}To activate manually in the future:${NC}"
case "$OSTYPE" in
    linux-gnu*)
        echo -e "  ${BOLD}source .venv/bin/activate${NC}"
        ;;
    msys*|cygwin*|win32*)
        echo -e "  ${BOLD}.venv/Scripts/activate${NC}"
        ;;
esac


print_header "Installing the Models..."
print_info "Running downloader.py..."
uv run python -m downloader
print_success "Download completed!"


print_header "Starting the System..."
case "$OSTYPE" in
    linux-gnu*)
        print_info "Launching via tmux.py..."
        uv run tmux.py
        ;;

    msys*|cygwin*|win32*)
        print_info "Launching via starter.py..."
        uv run starter.py
        ;;
esac