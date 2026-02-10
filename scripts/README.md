# BDK Toolbox Scripts

A collection of utility scripts for Kognitos development.

## Install Alias (`install-alias.sh`)

A generic installer that adds any script as a shell alias.

### Usage

```bash
./install-alias.sh <script-path> <alias-name> [-s]
```

### Options

| Option | Description |
|--------|-------------|
| `-s` | Source the script instead of executing it. Use this for scripts that set environment variables. |

### Examples

```bash
# Install the k8s context switcher (needs -s because it sets AWS_PROFILE)
./install-alias.sh ./k8s-context-switch/switch.sh ks -s

# Install the bump-bdk script
./install-alias.sh ./bump-bdk/bump-bdk.sh bump-bdk
```

---

## Available Scripts

### `k8s-context-switch/`

Quickly switch between Kubernetes clusters (dev, staging, prod, local) and automatically set the corresponding AWS profile.

```bash
# Install
./install-alias.sh ./k8s-context-switch/switch.sh ks -s

# Usage
ks dev      # Switch to development
ks staging  # Switch to staging
ks prod     # Switch to production
ks local    # Switch to local Kind cluster
ks status   # Show current context
```

### `bump-bdk/`

Automates bumping the BDK runtime version in a book repository and creating a PR.

```bash
# Install
./install-alias.sh ./bump-bdk/bump-bdk.sh bump-bdk

# Usage
bump-bdk sap                    # Bump book-sap
bump-bdk -d /path/to/book-sap   # Bump using custom path
```


