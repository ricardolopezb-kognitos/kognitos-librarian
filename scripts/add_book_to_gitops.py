#!/usr/bin/env python3
import argparse
import os
import subprocess
import shutil
from typing import List, Optional, Dict

# --- Configuration ---
GITHUB_ORGANIZATION = "kognitos"
GITOPS_REPO_NAME = "kognitos2-gitops"
DEFAULT_BRANCH = "main"

# Environment configuration: display name -> folder name
ENVIRONMENTS = {
    "dev": "dev",
    "staging": "stg",
    "prod": "prod"
}

# --- Templates for file contents ---

APPLICATIONSET_TEMPLATE = """apiVersion: argoproj.io/v1alpha1
kind: ApplicationSet
metadata:
  name: book-{book_name}
  namespace: argocd
spec:
  generators:
    - list:
        elements: []  # Populated per-environment via kustomize patches
  template:
    metadata:
      name: 'book-{book_name}-{{{{version}}}}'
      namespace: argocd
      annotations:
        argocd.argoproj.io/sync-wave: "4"
    spec:
      destination:
        namespace: bdk
        server: https://kubernetes.default.svc
      sources:
        - repoURL: 029812887339.dkr.ecr.us-west-2.amazonaws.com
          targetRevision: "{{{{chartVersion}}}}"
          chart: kognitos/helm/book-{book_name_underscore}
          helm:
            valueFiles:
              - $values/environments/dev/values/book-{book_name}-values.yaml
        - repoURL: git@github.com:kognitos/kognitos2-gitops.git
          targetRevision: HEAD
          ref: values
      project: default
      syncPolicy:
        automated:
          selfHeal: true
          prune: true
        syncOptions:
          - CreateNamespace=true
          - ServerSideApply=true
          - RespectIgnoreDifferences=true
        retry:
          limit: 5
          backoff:
            duration: 5s
            factor: 2
            maxDuration: 3m
"""

KUSTOMIZATION_TEMPLATE = """apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - applicationset.yaml
"""

VALUES_TEMPLATE = """image:
  repository: 029812887339.dkr.ecr.us-west-2.amazonaws.com/kognitos/book/{book_name_underscore}
"""

# Template for the patch to add to environments/dev/kustomization.yaml
KUSTOMIZATION_PATCH_TEMPLATE_DEV = """  - target:
      kind: ApplicationSet
      name: book-{book_name}
    patch: |-
      - op: replace
        path: /spec/generators/0/list/elements
        value:
          - version: "{version}"
            chartVersion: "{chart_version}"
"""

# Template for the patch to add to environments/stg or prod/kustomization.yaml
# These environments need the valueFiles path replacement as well
KUSTOMIZATION_PATCH_TEMPLATE_STG_PROD = """  - target:
      kind: ApplicationSet
      name: book-{book_name}
    patch: |-
      - op: replace
        path: /spec/template/spec/sources/0/helm/valueFiles/0
        value: $values/environments/{env_folder}/values/book-{book_name}-values.yaml
      - op: replace
        path: /spec/generators/0/list/elements
        value:
          - version: "{version}"
            chartVersion: "{chart_version}"
"""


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


def create_file(file_path: str, content: str):
    """Creates a file with the given content, creating parent directories if needed."""
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "w", encoding='utf-8') as f:
        f.write(content)
    print(f"✅ Created file: {file_path}")


def add_resource_to_kustomization(file_path: str, book_name: str) -> bool:
    """
    Adds a new resource entry to the resources list in kustomization.yaml.
    Returns True if added, False if already exists.
    """
    with open(file_path, "r", encoding='utf-8') as f:
        content = f.read()

    resource_entry = f"../../applications/book-{book_name}"
    
    # Check if entry already exists
    if resource_entry in content:
        return False

    # Find the resources section and add the new entry
    # We'll look for the last book entry in the resources list and add after it
    # Pattern to find lines like "  - ../../applications/book-*"
    lines = content.split('\n')
    new_lines = []
    resource_added = False
    in_resources = False
    last_book_index = -1

    for i, line in enumerate(lines):
        new_lines.append(line)
        
        # Track if we're in the resources section
        if line.strip() == 'resources:':
            in_resources = True
        elif in_resources and line.strip() and not line.strip().startswith('-') and not line.strip().startswith('#'):
            # We've left the resources section
            in_resources = False
        
        # Find the last book entry
        if in_resources and '../../applications/book-' in line:
            last_book_index = len(new_lines) - 1

    # Insert after the last book entry
    if last_book_index >= 0:
        new_entry = f"  - {resource_entry}"
        new_lines.insert(last_book_index + 1, new_entry)
        resource_added = True

    if resource_added:
        with open(file_path, "w", encoding='utf-8') as f:
            f.write('\n'.join(new_lines))
        return True
    
    return False


def add_patch_to_kustomization(file_path: str, book_name: str, version: str, chart_version: str, env_folder: str) -> str:
    """
    Appends a new ApplicationSet patch to the end of kustomization.yaml.
    Returns:
        - "added": if new patch was created
        - "exists": if patch for this book already exists
    """
    with open(file_path, "r", encoding='utf-8') as f:
        content = f.read()

    # Check if patch for this book already exists
    if f"name: book-{book_name}" in content:
        return "exists"

    # Use different template based on environment
    # dev uses simple template, stg/prod need valueFiles replacement
    if env_folder == "dev":
        patch_content = KUSTOMIZATION_PATCH_TEMPLATE_DEV.format(
            book_name=book_name,
            version=version,
            chart_version=chart_version
        )
    else:
        patch_content = KUSTOMIZATION_PATCH_TEMPLATE_STG_PROD.format(
            book_name=book_name,
            version=version,
            chart_version=chart_version,
            env_folder=env_folder
        )

    # Append to the end of the file
    # Make sure there's proper spacing
    if not content.endswith('\n'):
        content += '\n'
    
    content += patch_content

    with open(file_path, "w", encoding='utf-8') as f:
        f.write(content)
    
    return "added"


def add_version_to_existing_patch(file_path: str, book_name: str, version: str, chart_version: str) -> bool:
    """
    Adds a new version entry to an existing ApplicationSet patch.
    Returns True if version was added, False if version already exists.
    """
    with open(file_path, "r", encoding='utf-8') as f:
        lines = f.readlines()

    # Find the patch section for our specific book
    patch_start = -1
    patch_end = len(lines)
    
    for i, line in enumerate(lines):
        # Find where our book's patch starts
        if f"name: book-{book_name}" in line:
            patch_start = i
        # Find where the next patch starts (after we found our patch)
        elif patch_start >= 0 and "- target:" in line:
            patch_end = i
            break
    
    if patch_start < 0:
        return False  # Patch not found

    # Check if this version already exists within our patch section
    for i in range(patch_start, patch_end):
        if f'version: "{version}"' in lines[i]:
            return False  # Version already exists

    # Find the last chartVersion line within our patch section
    last_chart_version_index = -1
    indent_for_version = "          "  # Default indent
    
    for i in range(patch_start, patch_end):
        line = lines[i]
        if 'chartVersion:' in line:
            last_chart_version_index = i
        # Capture indentation from version lines
        if '- version:' in line:
            indent_for_version = line[:len(line) - len(line.lstrip())]

    if last_chart_version_index < 0:
        return False  # No chartVersion found in patch

    # Create new version entry
    new_version_entry = f'{indent_for_version}- version: "{version}"\n{indent_for_version}  chartVersion: "{chart_version}"\n'
    
    # Insert after the last chartVersion line
    lines.insert(last_chart_version_index + 1, new_version_entry)
    
    with open(file_path, "w", encoding='utf-8') as f:
        f.writelines(lines)
    
    return True


def process_environment(
    repo_path: str,
    book_name: str,
    version: str,
    chart_version: str,
    env_name: str,
    env_folder: str,
    is_new_book: bool
) -> List[str]:
    """
    Process a single environment: create values file and update kustomization.
    Returns a list of changes made.
    """
    changes_list = []
    
    print(f"\n  --- Processing environment: {env_name} ({env_folder}) ---")

    # Create the values file in environments/<env>/values
    values_folder = os.path.join(repo_path, "environments", env_folder, "values")
    values_file = os.path.join(values_folder, f"book-{book_name}-values.yaml")
    
    if os.path.exists(values_file):
        print(f"  ⚠️ Values file for '{book_name}' already exists in {env_name}, skipping.")
    else:
        book_name_underscore = book_name.replace('-', '_')
        values_content = VALUES_TEMPLATE.format(book_name=book_name, book_name_underscore=book_name_underscore)
        create_file(values_file, values_content)
        changes_list.append(f"- Created `environments/{env_folder}/values/book-{book_name}-values.yaml`")

    # Update environments/<env>/kustomization.yaml
    env_kustomization_file = os.path.join(repo_path, "environments", env_folder, "kustomization.yaml")
    
    if os.path.exists(env_kustomization_file):
        # Add resource entry
        if add_resource_to_kustomization(env_kustomization_file, book_name):
            print(f"  ✅ Added resource entry for book-{book_name} to environments/{env_folder}/kustomization.yaml")
            changes_list.append(f"- Added resource entry to `environments/{env_folder}/kustomization.yaml`")
        else:
            print(f"  ⚠️ Resource entry for book-{book_name} already exists in {env_name} kustomization.yaml")

        # Add patch entry or add version to existing patch
        patch_result = add_patch_to_kustomization(env_kustomization_file, book_name, version, chart_version, env_folder)
        if patch_result == "added":
            print(f"  ✅ Added new patch entry for book-{book_name} to environments/{env_folder}/kustomization.yaml")
            changes_list.append(f"- Added ApplicationSet patch to `environments/{env_folder}/kustomization.yaml`")
        elif patch_result == "exists":
            # Try to add version to existing patch
            if add_version_to_existing_patch(env_kustomization_file, book_name, version, chart_version):
                print(f"  ✅ Added version {version} to existing patch for book-{book_name} in {env_name}")
                changes_list.append(f"- Added version `{version}` to existing patch in `environments/{env_folder}/kustomization.yaml`")
            else:
                print(f"  ⚠️ Version {version} already exists in patch for book-{book_name} in {env_name}")
    else:
        print(f"  ⚠️ environments/{env_folder}/kustomization.yaml not found, skipping {env_name}")

    return changes_list


def process_gitops_repository(
    book_name: str,
    version: str,
    chart_version: str,
    base_dir: str,
    selected_environments: Dict[str, str]
) -> Optional[str]:
    """
    Creates the necessary files and folders for the book in the gitops repo,
    then creates a draft PR.
    """
    repo_path = os.path.join(base_dir, GITOPS_REPO_NAME)

    print(f"\n--- Processing repository: {GITOPS_REPO_NAME} ---")

    # 1. Go to the default branch and pull latest changes
    run_command(["git", "checkout", DEFAULT_BRANCH], cwd=repo_path)
    run_command(["git", "pull", "origin", DEFAULT_BRANCH], cwd=repo_path)

    # Check if this is a new book or adding version to existing
    app_folder = os.path.join(repo_path, "applications", f"book-{book_name}")
    is_new_book = not os.path.exists(app_folder)

    # Create environment suffix for branch name
    env_suffix = "-".join(sorted(selected_environments.keys()))

    # Set branch name and commit message based on whether it's a new book or version update
    if is_new_book:
        branch_name = f"add-book-{book_name}-{env_suffix}"
        commit_message = f"feat: Add gitops configuration for book-{book_name} ({env_suffix})"
    else:
        branch_name = f"add-book-{book_name}-v{version}-{env_suffix}"
        commit_message = f"feat: Add version {version} for book-{book_name} ({env_suffix})"

    # 2. Create a new branch (delete if it exists locally)
    try:
        run_command(["git", "branch", "-D", branch_name], cwd=repo_path, suppress_error_log=True)
        print(f"Deleted existing local branch: {branch_name}")
    except subprocess.CalledProcessError:
        print(f"Branch '{branch_name}' does not exist, creating it...")
    run_command(["git", "checkout", "-b", branch_name], cwd=repo_path)

    changes_list = []

    # 3. Create the application folder and files (only once, not per environment)
    if is_new_book:
        # Create applicationset.yaml
        book_name_underscore = book_name.replace('-', '_')
        applicationset_content = APPLICATIONSET_TEMPLATE.format(book_name=book_name, book_name_underscore=book_name_underscore)
        create_file(os.path.join(app_folder, "applicationset.yaml"), applicationset_content)

        # Create kustomization.yaml
        kustomization_content = KUSTOMIZATION_TEMPLATE.format(book_name=book_name)
        create_file(os.path.join(app_folder, "kustomization.yaml"), kustomization_content)
        changes_list.append(f"- Created `applications/book-{book_name}/applicationset.yaml`")
        changes_list.append(f"- Created `applications/book-{book_name}/kustomization.yaml`")
    else:
        print(f"⚠️ Application folder for '{book_name}' already exists, skipping folder creation.")

    # 4. Process each selected environment
    for env_name, env_folder in selected_environments.items():
        env_changes = process_environment(
            repo_path, book_name, version, chart_version,
            env_name, env_folder, is_new_book
        )
        changes_list.extend(env_changes)

    if not changes_list:
        print(f"⚠️ No changes were made. Version '{version}' for book '{book_name}' may already exist in all environments.")
        run_command(["git", "checkout", DEFAULT_BRANCH], cwd=repo_path)
        return None

    # 5. Stage all changes
    run_command(["git", "add", "."], cwd=repo_path)

    # 6. Commit and Push
    run_command(["git", "commit", "-m", commit_message], cwd=repo_path)
    run_command(["git", "push", "-u", "origin", branch_name, "--force"], cwd=repo_path)

    # 7. Create Draft Pull Request
    changes_str = '\n'.join(changes_list)
    env_list = ', '.join(selected_environments.keys())
    pr_body = f"""This is an automated PR for `book-{book_name}`.

## Environments: {env_list}

## Changes:
{changes_str}

## Version Info:
- version: `{version}`
- chartVersion: `{chart_version}`
"""
    gh_command = [
        "gh", "pr", "create",
        "--title", commit_message,
        "--body", pr_body,
        "--repo", f"{GITHUB_ORGANIZATION}/{GITOPS_REPO_NAME}",
        "--draft"
    ]

    pr_url = run_command(gh_command, cwd=repo_path)
    print(f"✅ Successfully created Draft PR: {pr_url}")

    # 8. Return to default branch for cleanliness
    run_command(["git", "checkout", DEFAULT_BRANCH], cwd=repo_path)
    return pr_url


def prompt_yes_no(prompt: str, default: bool) -> bool:
    """Prompt for yes/no with a default value."""
    default_str = "Y/n" if default else "y/N"
    response = input(f"{prompt} [{default_str}]: ").strip().lower()
    
    if not response:
        return default
    return response in ('y', 'yes', 'si', 's')


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Kognitos GitOps Book Configuration Automator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                    # Interactive mode (prompts for everything)
  %(prog)s -d -s              # Deploy to dev and staging only
  %(prog)s -d -s -p           # Deploy to all environments
  %(prog)s -p                 # Deploy to prod only
        """
    )
    parser.add_argument("-d", "--dev", action="store_true", help="Deploy to dev environment")
    parser.add_argument("-s", "--staging", action="store_true", help="Deploy to staging environment")
    parser.add_argument("-p", "--prod", action="store_true", help="Deploy to prod environment")
    return parser.parse_args()


def main():
    """Main function to run the interactive questionnaire and orchestrate the process."""
    args = parse_arguments()
    
    print("🚀 Welcome to the Kognitos GitOps Book Configuration Automator 🚀")

    check_prerequisites()

    # --- Interactive Questions ---
    book_name = ""
    while not book_name:
        book_name = input("\nPlease enter the name of the new book (e.g., 'my-new-app'): ").strip()
        if not book_name:
            print("Book name cannot be empty.")

    # Version input with default (chartVersion is auto-derived)
    default_version = "2-0-0"
    
    version_input = input(f"Enter the version (e.g., '2-0-0') [default: {default_version}]: ").strip()
    version = version_input or default_version
    
    # Auto-derive chartVersion from version (replace '-' with '.')
    chart_version = version.replace('-', '.')

    # Environment selection - use flags if provided, otherwise prompt interactively
    selected_environments = {}
    
    # Check if any environment flags were provided
    flags_provided = args.dev or args.staging or args.prod
    
    if flags_provided:
        # Use environments from command line flags
        print("\n--- Environment Selection (from flags) ---")
        if args.dev:
            selected_environments["dev"] = ENVIRONMENTS["dev"]
        if args.staging:
            selected_environments["staging"] = ENVIRONMENTS["staging"]
        if args.prod:
            selected_environments["prod"] = ENVIRONMENTS["prod"]
    else:
        # Interactive environment selection
        print("\n--- Environment Selection ---")
        if prompt_yes_no("Deploy to dev?", default=True):
            selected_environments["dev"] = ENVIRONMENTS["dev"]
        
        if prompt_yes_no("Deploy to staging?", default=True):
            selected_environments["staging"] = ENVIRONMENTS["staging"]
        
        if prompt_yes_no("Deploy to prod?", default=False):
            selected_environments["prod"] = ENVIRONMENTS["prod"]

    if not selected_environments:
        print("❌ ERROR: At least one environment must be selected.")
        exit(1)

    # Base directory
    default_path = os.path.expanduser("~/kognitos")
    base_dir_input = input(f"\nEnter the base directory where your repos are cloned [default: {default_path}]: ").strip()
    base_dir = base_dir_input or default_path

    if not os.path.isdir(base_dir):
        print(f"❌ ERROR: Base directory not found at '{base_dir}'. Please provide a valid path.")
        exit(1)

    # Validate that the gitops repo exists
    repo_path = os.path.join(base_dir, GITOPS_REPO_NAME)
    if not os.path.isdir(repo_path):
        print(f"❌ ERROR: Repository '{GITOPS_REPO_NAME}' not found inside '{base_dir}'.")
        print(f"Please clone it first: git clone https://github.com/{GITHUB_ORGANIZATION}/{GITOPS_REPO_NAME}.git")
        exit(1)
    print(f"✅ GitOps repository found in '{base_dir}'.")

    print(f"\n🚀 Starting process for book: {book_name}")
    print(f"   Version: {version}")
    print(f"   Chart Version: {chart_version}")
    print(f"   Environments: {', '.join(selected_environments.keys())}")

    try:
        pr_url = process_gitops_repository(book_name, version, chart_version, base_dir, selected_environments)
    except Exception as e:
        print(f"\nAn error occurred during the process: {e}")
        print("Please check the logs above and resolve any issues before retrying.")
        exit(1)

    print("\n\n🎉 --- All Done! --- 🎉")
    if pr_url:
        print("The following draft pull request has been created:")
        print(f"  - {pr_url}")
    else:
        print("No pull request was created. The book configuration may already exist.")


if __name__ == "__main__":
    main()
