#!/bin/bash

set -e

# Default book directory base
BOOK_BASE="${BOOK_BASE:-$HOME/kognitos}"

# Usage
usage() {
    echo "Usage: $0 <book-name>"
    echo "       $0 -d <directory>"
    echo ""
    echo "Bumps the BDK runtime version in a book repository."
    echo ""
    echo "Arguments:"
    echo "  book-name    Name of the book (e.g., 'sap' for book-sap)"
    echo ""
    echo "Options:"
    echo "  -d <dir>     Specify the book directory directly (instead of book name)"
    echo ""
    echo "Environment variables:"
    echo "  BOOK_BASE    Base directory for books (default: ~/kognitos)"
    echo ""
    echo "Examples:"
    echo "  $0 sap                        # Uses ~/kognitos/book-sap"
    echo "  $0 -d /path/to/book-sap       # Uses specified directory"
    echo "  BOOK_BASE=/path/to/books $0 sap"
    exit 1
}

# Parse options
BOOK_DIR=""
while getopts ":d:" opt; do
    case $opt in
        d)
            BOOK_DIR="$OPTARG"
            ;;
        \?)
            echo "❌ Invalid option: -$OPTARG"
            usage
            ;;
        :)
            echo "❌ Option -$OPTARG requires an argument"
            usage
            ;;
    esac
done
shift $((OPTIND - 1))

# Determine book directory and name
if [ -n "$BOOK_DIR" ]; then
    # Directory provided via -d, extract book name from directory
    BOOK_NAME=$(basename "$BOOK_DIR")
elif [ -n "$1" ]; then
    # Book name provided as argument
    BOOK_NAME="$1"
    BOOK_DIR="$BOOK_BASE/book-$BOOK_NAME"
else
    usage
fi

# Check if book directory exists
if [ ! -d "$BOOK_DIR" ]; then
    echo "❌ Error: Book directory not found: $BOOK_DIR"
    exit 1
fi

# Check if gh CLI is installed
if ! command -v gh &> /dev/null; then
    echo "❌ Error: GitHub CLI (gh) is not installed"
    echo "   Install it with: brew install gh"
    exit 1
fi

# Check if gh is authenticated
if ! gh auth status &> /dev/null; then
    echo "❌ Error: GitHub CLI is not authenticated"
    echo "   Run: gh auth login"
    exit 1
fi

echo "🚀 Bumping BDK runtime in book-$BOOK_NAME"
echo ""

cd "$BOOK_DIR"

# Save current state
ORIGINAL_BRANCH=$(git branch --show-current)
STASH_CREATED=false

echo "📝 Current branch: $ORIGINAL_BRANCH"

# Check for uncommitted changes and stash them
if ! git diff --quiet || ! git diff --cached --quiet; then
    echo "💾 Stashing uncommitted changes..."
    git stash push -m "bump-bdk-script: auto-stash before bump"
    STASH_CREATED=true
    echo "✓ Changes stashed"
else
    echo "✓ No uncommitted changes to stash"
fi

echo ""

# Function to restore original state
restore_state() {
    echo ""
    echo "🔄 Restoring original state..."
    
    git checkout "$ORIGINAL_BRANCH" 2>/dev/null || true
    
    if [ "$STASH_CREATED" = true ]; then
        echo "📦 Restoring stashed changes..."
        git stash pop || echo "⚠️  Warning: Could not restore stash automatically"
    fi
    
    echo "✓ Restored to branch: $ORIGINAL_BRANCH"
}

# Set trap to restore state on error
trap restore_state EXIT

# Checkout main and pull latest
echo "📥 Checking out main and pulling latest..."
git checkout main
git pull origin main
echo "✓ Updated to latest main"
echo ""

# Run poetry bdk update
echo "🔄 Running poetry bdk update..."
poetry bdk update
echo "✓ BDK update complete"
echo ""

# Extract new version from pyproject.toml
NEW_VERSION=$(grep 'bdk_runtime_version' pyproject.toml | sed 's/.*= *"\([^"]*\)".*/\1/')

if [ -z "$NEW_VERSION" ]; then
    echo "❌ Error: Could not extract bdk_runtime_version from pyproject.toml"
    exit 1
fi

echo "📦 New runtime version: $NEW_VERSION"
echo ""

# Check if there are actual changes
if git diff --quiet pyproject.toml; then
    echo "ℹ️  No changes detected - runtime is already up to date"
    trap - EXIT
    restore_state
    exit 0
fi

# Create new branch
BRANCH_NAME="bump-runtime-to-$NEW_VERSION"
echo "🌿 Creating branch: $BRANCH_NAME"
git checkout -b "$BRANCH_NAME"
echo ""

# Commit the change
COMMIT_MSG="fix: Bump Runtime to v$NEW_VERSION"
echo "📝 Committing: $COMMIT_MSG"
git add pyproject.toml poetry.lock
git commit -m "$COMMIT_MSG"
echo ""

# Push and create PR
echo "🚀 Pushing and creating PR..."
git push -u origin "$BRANCH_NAME"

PR_URL=$(gh pr create --title "$COMMIT_MSG" --body "" --base main)
echo ""
echo "✅ PR created: $PR_URL"

# Remove trap since we'll restore manually
trap - EXIT

# Restore original state
restore_state

echo ""
echo "✅ Done! PR is ready for review: $PR_URL"

