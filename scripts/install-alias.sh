#!/bin/bash

set -e

# Usage
usage() {
    echo "Usage: $0 <script-path> <alias-name> [-s]"
    echo ""
    echo "Installs a script as a shell alias."
    echo ""
    echo "Arguments:"
    echo "  script-path    Path to the script to install"
    echo "  alias-name     Name of the alias to create"
    echo ""
    echo "Options:"
    echo "  -s             Source the script instead of executing it"
    echo "                 (use for scripts that set environment variables)"
    echo ""
    echo "Examples:"
    echo "  $0 ./my-script.sh myscript"
    echo "  $0 ./env-setter.sh setenv -s"
    exit 1
}

# Check arguments
if [ -z "$1" ] || [ -z "$2" ]; then
    usage
fi

SCRIPT_PATH="$1"
ALIAS_NAME="$2"
SOURCE_MODE=false

# Check for -s flag
if [ "$3" = "-s" ]; then
    SOURCE_MODE=true
fi

# Resolve to absolute path
SCRIPT_PATH="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)/$(basename "$SCRIPT_PATH")"

# Check if script exists
if [ ! -f "$SCRIPT_PATH" ]; then
    echo "❌ Error: Script not found: $SCRIPT_PATH"
    exit 1
fi

# Make sure script is executable
if [ ! -x "$SCRIPT_PATH" ]; then
    echo "📝 Making script executable..."
    chmod +x "$SCRIPT_PATH"
fi

echo "🚀 Installing alias '$ALIAS_NAME'"
echo ""
echo "📝 Script: $SCRIPT_PATH"
if [ "$SOURCE_MODE" = true ]; then
    echo "📝 Mode: source (for environment variables)"
else
    echo "📝 Mode: execute"
fi
echo ""

# Ask for shell preference
echo "Which shell would you like to install to?"
echo "1) zsh  (~/.zshrc)"
echo "2) bash (~/.bashrc)"
echo ""
read -p "Enter choice [1-2]: " shell_choice

case $shell_choice in
    1)
        SHELL_CONFIG="$HOME/.zshrc"
        SHELL_NAME="zsh"
        ;;
    2)
        SHELL_CONFIG="$HOME/.bashrc"
        SHELL_NAME="bash"
        ;;
    *)
        echo "Invalid choice. Defaulting to zsh"
        SHELL_CONFIG="$HOME/.zshrc"
        SHELL_NAME="zsh"
        ;;
esac

echo ""
echo "📝 Config file: $SHELL_CONFIG"
echo ""

# Build the alias command
if [ "$SOURCE_MODE" = true ]; then
    ALIAS_CMD="alias $ALIAS_NAME='source $SCRIPT_PATH'"
else
    ALIAS_CMD="alias $ALIAS_NAME='$SCRIPT_PATH'"
fi

# Remove any existing alias with the same name for this script
if [ -f "$SHELL_CONFIG" ]; then
    # Create backup
    cp "$SHELL_CONFIG" "${SHELL_CONFIG}.bak"
    
    # Remove old aliases pointing to this script
    grep -v "# Alias: $ALIAS_NAME" "$SHELL_CONFIG" | \
    grep -v "alias $ALIAS_NAME=" > "${SHELL_CONFIG}.tmp" 2>/dev/null && \
    mv "${SHELL_CONFIG}.tmp" "$SHELL_CONFIG" || true
fi

# Add the new alias
echo "" >> "$SHELL_CONFIG"
echo "# Alias: $ALIAS_NAME" >> "$SHELL_CONFIG"
echo "$ALIAS_CMD" >> "$SHELL_CONFIG"

echo "✓ Alias added to $SHELL_CONFIG"
echo ""
echo "✅ Installation complete!"
echo ""
echo "To start using it, reload your shell:"
echo ""
echo "  source $SHELL_CONFIG"
echo ""
echo "Or just open a new terminal window."

