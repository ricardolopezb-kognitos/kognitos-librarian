# BDK Runtime Bump Script

Automates the process of bumping the BDK runtime version in a book repository and creating a PR.

## Prerequisites

- [GitHub CLI](https://cli.github.com/) (`gh`) installed and authenticated
- [Poetry](https://python-poetry.org/) with the BDK plugin installed
- Git configured with push access to the book repository

## Usage

```bash
# Using book name (looks in ~/kognitos/book-<name>)
./bump-bdk.sh sap
./bump-bdk.sh salesforce

# Using custom directory
./bump-bdk.sh -d /path/to/book-sap

# Using custom base directory
BOOK_BASE=/custom/path ./bump-bdk.sh sap
```

## What It Does

1. **Saves your work** — Stashes any uncommitted changes and remembers your current branch
2. **Updates main** — Checks out `main` and pulls the latest changes
3. **Runs the update** — Executes `poetry bdk update` to get the latest runtime version
4. **Creates a PR** — Creates a new branch, commits, pushes, and opens a PR via GitHub CLI
5. **Restores your state** — Returns to your original branch and restores stashed changes

## Options

| Option | Description |
|--------|-------------|
| `-d <dir>` | Specify the book directory directly (instead of using book name) |

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `BOOK_BASE` | `~/kognitos` | Base directory where book repositories are located |

## Example Output

```
🚀 Bumping BDK runtime in book-sap

📝 Current branch: feature/my-work
💾 Stashing uncommitted changes...
✓ Changes stashed

📥 Checking out main and pulling latest...
✓ Updated to latest main

🔄 Running poetry bdk update...
✓ BDK update complete

📦 New runtime version: 3.75.0

🌿 Creating branch: bump-runtime-to-3.75.0

📝 Committing: fix: Bump Runtime to v3.75.0

🚀 Pushing and creating PR...
✅ PR created: https://github.com/kognitos/book-sap/pull/123

🔄 Restoring original state...
📦 Restoring stashed changes...
✓ Restored to branch: feature/my-work

✅ Done! PR is ready for review.
```

## Error Handling

- If the script fails at any point, it will automatically restore your original branch and stashed changes
- If the runtime is already up to date, the script exits early without creating a PR


