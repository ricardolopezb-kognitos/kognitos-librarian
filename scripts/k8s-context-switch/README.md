# Kubernetes Context Switcher

A simple utility to quickly switch between Kubernetes clusters and automatically set the corresponding AWS profile.

## Installation

From the `scripts/` directory, run:

```bash
./install-alias.sh ./k8s-context-switch/switch.sh ks -s
```

The `-s` flag is required because this script sets environment variables (`AWS_PROFILE`).

Then reload your shell:

```bash
source ~/.zshrc  # or ~/.bashrc
```

## Usage

After installation, use the alias to switch contexts:

```bash
# Switch to development
ks dev

# Switch to staging
ks stg
ks staging

# Switch to production
ks prd
ks prod
ks production

# Switch to local Kind cluster
ks local
ks transwarp

# Check current context and AWS profile
ks status
```

## Environments

| Command | Cluster | AWS Profile |
|---------|---------|-------------|
| `dev` | kognitos-dev | developer-dev |
| `stg`, `staging` | kognitos-stg | developer-stg |
| `prd`, `prod`, `production` | kognitos-prod | developer-prod |
| `local`, `transwarp` | kind-voyager (local) | *(unset)* |

## How It Works

The switch script:
1. Validates the AWS profile exists in your config
2. Sets the appropriate `AWS_PROFILE` environment variable
3. Runs `kubectl config use-context` to switch the active context
4. Prints confirmation of the switch

Because environment variables need to persist in your current shell, the script must be **sourced** (not executed directly). The alias handles this automatically.

## Manual Usage

If you prefer not to use the installer, you can source the script directly:

```bash
source /path/to/switch.sh dev
```

Or add your own alias to your shell config:

```bash
alias ks='source /path/to/switch.sh'
```
