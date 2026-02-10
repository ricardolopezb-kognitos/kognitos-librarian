#!/usr/bin/env python3
import os
import re
import subprocess
import shutil
from typing import List, Dict, Optional

# --- Configuration ---
# Your GitHub organization name
GITHUB_ORGANIZATION = "kognitos"
# The default branch for your repositories
DEFAULT_BRANCH = "main"

# --- Templates for the content to be added ---
# The templates use different placeholders for each name format.

# Template for infrastructure/bdk-resources.tf
INFRA_ECR_TEMPLATE = """
# {program_name_title}
module "{program_name_underscore}_repos" {{
  source    = "./modules/bdk-ecr-repos"
  book_name = "{program_name_hyphen}"
}}
"""

# Template for operations/bdk-pipeline/repo-setup.tf
OPERATIONS_REPO_TEMPLATE = """
module "book-{program_name_hyphen}" {{
  source                   = "./module/"
  github_repo              = "book-{program_name_hyphen}"
  bdk-pipeline-secret-name = aws_secretsmanager_secret.bdk-pipeline-secret.name
  providers = {{
    github.kognitos = github.kognitos_main
  }}
}}
"""

# --- Repository Definitions ---
# This list drives the entire process. Each dictionary defines a task.
# "insert_mode" can be:
#   - "append" (default): append content to end of file
#   - "list_insert": insert an entry into a Terraform list identified by "list_name"
REPOSITORIES_CONFIG = [
    {
        "repo_name": "infrastructure",
        "file_path": "bdk-resources.tf",
        "content_template": INFRA_ECR_TEMPLATE,
        "pr_title": "feat: Add ECR/Helm repositories for the {program_name_hyphen} book",
        "insert_mode": "append",
    },
    {
        "repo_name": "operations",
        "file_path": "bdk-pipeline/repo-setup.tf",
        "content_template": OPERATIONS_REPO_TEMPLATE,
        "pr_title": "feat: Add GitHub repo setup for the {program_name_hyphen} book",
        "insert_mode": "append",
    },
    {
        "repo_name": "operations",
        "file_path": "kognitos-central-ecr-aws-account/voyager-ecr-repos.tf",
        "list_name": "kognitos_books",
        "pr_title": "feat: Add book entry to kognitos_books list for {program_name_hyphen}",
        "insert_mode": "list_insert",
    },
]

def check_prerequisites():
    """Checks if git and gh are installed and in the PATH."""
    print("--- Checking prerequisites ---")
    if not shutil.which("git"):
        print("❌ ERROR: 'git' command not found. Please install Git.")
        exit(1)
    if not shutil.which("gh"):
        print("❌ ERROR: 'gh' command not found. Please install the GitHub CLI and authenticate with 'gh auth login'.")
        exit(1)
    print("✅ Git and GitHub CLI are installed.")


def insert_into_terraform_list(file_path: str, list_name: str, new_entry: str) -> bool:
    """
    Inserts a new entry into a Terraform list variable.
    Returns True if insertion was successful, False if entry already exists.
    
    The function finds the list by name and inserts the new entry at the end,
    just before the closing bracket.
    """
    with open(file_path, "r", encoding='utf-8') as f:
        content = f.read()
    
    # Check if entry already exists
    if f'"{new_entry}"' in content:
        return False
    
    # Pattern to find the list and its contents
    # Matches: list_name = [ ... ]
    # We need to find the closing ] of this specific list
    pattern = rf'({list_name}\s*=\s*\[)'
    match = re.search(pattern, content)
    
    if not match:
        raise ValueError(f"Could not find list '{list_name}' in {file_path}")
    
    # Find the position after the opening bracket
    start_pos = match.end()
    
    # Now we need to find the matching closing bracket
    # We'll count brackets to handle nested structures
    bracket_count = 1
    pos = start_pos
    while pos < len(content) and bracket_count > 0:
        if content[pos] == '[':
            bracket_count += 1
        elif content[pos] == ']':
            bracket_count -= 1
        pos += 1
    
    if bracket_count != 0:
        raise ValueError(f"Unmatched brackets in list '{list_name}'")
    
    # pos is now right after the closing bracket
    # We want to insert before the closing bracket
    closing_bracket_pos = pos - 1
    
    # Find the last entry in the list to determine indentation
    # Look backwards from closing bracket to find the last non-whitespace content
    list_content = content[start_pos:closing_bracket_pos]
    
    # Determine the indentation by looking at existing entries
    indent_match = re.search(r'\n(\s+)"[^"]+",?\s*$', list_content)
    if indent_match:
        indent = indent_match.group(1)
    else:
        indent = "    "  # Default to 4 spaces
    
    # Create the new entry line
    new_line = f'{indent}"{new_entry}",\n'
    
    # Insert the new entry before the closing bracket
    # First, ensure there's a newline before the closing bracket if needed
    before_bracket = content[:closing_bracket_pos].rstrip()
    after_bracket = content[closing_bracket_pos:]
    
    # Check if the last character before ] is a comma or needs one
    if before_bracket and before_bracket[-1] not in ',[\n':
        before_bracket += ','
    
    new_content = before_bracket + '\n' + new_line.rstrip('\n') + '\n' + indent[:-2] + after_bracket.lstrip()
    
    # Simpler approach: just insert before the closing ]
    # Find where to insert (right before the ])
    insert_pos = closing_bracket_pos
    
    # Go back to find if we need a comma after last entry
    pre_content = content[:insert_pos].rstrip()
    post_content = content[insert_pos:]
    
    # Check if last non-whitespace char needs a comma
    if pre_content[-1] == ',':
        # Already has trailing comma, just add new entry
        new_content = pre_content + f'\n{indent}"{new_entry}",' + '\n' + indent[:-2] + post_content.lstrip()
    elif pre_content[-1] == '[':
        # Empty list, add first entry
        new_content = pre_content + f'\n{indent}"{new_entry}",' + '\n' + indent[:-2] + post_content.lstrip()
    else:
        # Need to add comma to previous entry
        new_content = pre_content + ',' + f'\n{indent}"{new_entry}",' + '\n' + indent[:-2] + post_content.lstrip()
    
    with open(file_path, "w", encoding='utf-8') as f:
        f.write(new_content)
    
    return True

def run_command(command: List[str], cwd: str, suppress_error_log: bool = False) -> str:
    """Runs a shell command and returns its stdout, raises exception on error."""
    print(f"[{os.path.basename(cwd)}] Executing: {' '.join(command)}")
    try:
        result = subprocess.run(
            command,
            cwd=cwd,
            check=True,
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        if not suppress_error_log:
            print(f"❌ ERROR: Command failed in {cwd}")
            print(f"Stderr: {e.stderr}")
            print(f"Stdout: {e.stdout}")
        raise

def process_repository(
    config: Dict[str, str],
    program_name_hyphen: str,
    base_dir: str
) -> Optional[str]:
    """
    Performs all actions for a single repository:
    branch, modify, commit, push, and create a draft PR.
    """
    repo_name = config["repo_name"]
    repo_path = os.path.join(base_dir, repo_name)
    insert_mode = config.get("insert_mode", "append")
    
    print(f"\n--- Processing repository: {repo_name} ({config['file_path']}) ---")

    # --- Automatic Name Handling ---
    program_name_underscore = program_name_hyphen.replace('-', '_')
    program_name_title = program_name_hyphen.replace('-', ' ').title()
    
    # Create unique branch name based on repo and file to avoid conflicts
    file_identifier = config["file_path"].replace("/", "-").replace(".tf", "")
    branch_name = f"add-book-{program_name_hyphen}-{file_identifier}"
    commit_message = config["pr_title"].format(program_name_hyphen=program_name_hyphen)

    # 1. Go to the default branch and pull latest changes
    run_command(["git", "checkout", DEFAULT_BRANCH], cwd=repo_path)
    run_command(["git", "pull", "origin", DEFAULT_BRANCH], cwd=repo_path)
    
    # 2. Create a new branch (delete if it exists locally)
    try:
        run_command(["git", "branch", "-D", branch_name], cwd=repo_path, suppress_error_log=True)
        print(f"Deleted existing local branch: {branch_name}")
    except subprocess.CalledProcessError:
        print(f"Branch '{branch_name}' does not exist, creating it...")
    run_command(["git", "checkout", "-b", branch_name], cwd=repo_path)

    # 3. Modify the file based on insert_mode
    file_to_modify = os.path.join(repo_path, config["file_path"])
    
    if insert_mode == "list_insert":
        # Insert into a Terraform list
        list_name = config["list_name"]
        try:
            inserted = insert_into_terraform_list(file_to_modify, list_name, program_name_underscore)
            if not inserted:
                print(f"⚠️ Entry '{program_name_underscore}' already exists in {list_name}, skipping.")
                run_command(["git", "checkout", DEFAULT_BRANCH], cwd=repo_path)
                return None
            print(f"✅ Inserted '{program_name_underscore}' into {list_name} in {config['file_path']}")
        except Exception as e:
            print(f"❌ ERROR inserting into list: {e}")
            run_command(["git", "checkout", DEFAULT_BRANCH], cwd=repo_path)
            raise
    else:
        # Default: append mode
        new_content = config["content_template"].format(
            program_name_underscore=program_name_underscore,
            program_name_hyphen=program_name_hyphen,
            program_name_title=program_name_title
        ).strip()

        # Check for idempotency
        content_exists = False
        if os.path.exists(file_to_modify):
            with open(file_to_modify, "r", encoding='utf-8') as f:
                existing_content = f.read()
                # Check if a unique part of the new content is already in the file.
                if f'"{program_name_underscore}_repos"' in existing_content or \
                   f'"kognitos/book/{program_name_hyphen}"' in existing_content or \
                   f'module "book-{program_name_hyphen}"' in existing_content:
                    content_exists = True

        if content_exists:
            print(f"⚠️ Content for '{program_name_hyphen}' already exists in {config['file_path']}, skipping.")
            run_command(["git", "checkout", DEFAULT_BRANCH], cwd=repo_path)
            return None
        else:
            with open(file_to_modify, "a", encoding='utf-8') as f:
                f.write("\n" + new_content + "\n")
            print(f"✅ Appended content to {config['file_path']}")

    # 4. Commit and Push
    run_command(["git", "add", config["file_path"]], cwd=repo_path)
    run_command(["git", "commit", "-m", commit_message], cwd=repo_path)
    run_command(["git", "push", "-u", "origin", branch_name, "--force"], cwd=repo_path)

    # 5. Create Draft Pull Request
    pr_body = f"This is an automated PR to add support for the `{program_name_hyphen}` book."
    gh_command = [
        "gh", "pr", "create",
        "--title", commit_message,
        "--body", pr_body,
        "--repo", f"{GITHUB_ORGANIZATION}/{repo_name}",
        "--draft"
    ]
    
    pr_url = run_command(gh_command, cwd=repo_path)
    print(f"✅ Successfully created Draft PR: {pr_url}")

    # 6. Return to default branch for cleanliness
    run_command(["git", "checkout", DEFAULT_BRANCH], cwd=repo_path)
    return pr_url

def main():
    """Main function to run the interactive questionnaire and orchestrate the process."""
    print("🚀 Welcome to the Kognitos New Book PR Automator 🚀")
    
    check_prerequisites()

    # --- Interactive Questions ---
    program_name_hyphen = ""
    while not program_name_hyphen:
        program_name_hyphen = input("\nPlease enter the name of the new book (e.g., 'my-new-app'): ").strip()
        if not program_name_hyphen:
            print("Book name cannot be empty.")

    default_path = os.path.expanduser("~/kognitos")
    base_dir_input = input(f"Enter the base directory where your repos are cloned [default: {default_path}]: ").strip()
    base_dir = base_dir_input or default_path
    
    if not os.path.isdir(base_dir):
        print(f"❌ ERROR: Base directory not found at '{base_dir}'. Please provide a valid path.")
        exit(1)
        
    # Validate that all required repo directories exist
    for config in REPOSITORIES_CONFIG:
        repo_path = os.path.join(base_dir, config['repo_name'])
        if not os.path.isdir(repo_path):
            print(f"❌ ERROR: Repository '{config['repo_name']}' not found inside '{base_dir}'.")
            exit(1)
    print(f"✅ All repository directories found in '{base_dir}'.")

    print(f"\n🚀 Starting process for book: {program_name_hyphen}")

    created_prs = []
    try:
        for config in REPOSITORIES_CONFIG:
            pr_url = process_repository(config, program_name_hyphen, base_dir)
            if pr_url:
                created_prs.append(pr_url)
    except Exception as e:
        print(f"\nAn error occurred during the process: {e}")
        print("Please check the logs above and resolve any issues before retrying.")
        exit(1)

    print("\n\n🎉 --- All Done! --- 🎉")
    if created_prs:
        print("The following draft pull requests have been created:")
        for url in created_prs:
            print(f"  - {url}")
    else:
        print("No pull requests were created. Please check the logs for errors.")

if __name__ == "__main__":
    main()
