#!/bin/bash

# Function to check if AWS profile exists
check_aws_profile() {
    local profile="$1"
    if ! aws configure list-profiles 2>/dev/null | grep -q "^${profile}$"; then
        echo "⚠️  Warning: AWS profile '$profile' not found in your AWS config"
        echo "   Run the './setup-access.sh <profile>' script in the Gitops repo to set it up"
        return 1
    fi
    return 0
}

case "$1" in
    dev)
        export AWS_PROFILE=developer-dev
        if check_aws_profile "$AWS_PROFILE" && kubectl config use-context arn:aws:eks:us-west-2:530085488818:cluster/kognitos-dev; then
            echo "✓ Switched to kognitos-dev (AWS Profile: developer-dev)"
        fi
        ;;
    stg|staging)
        export AWS_PROFILE=developer-stg
        if check_aws_profile "$AWS_PROFILE" && kubectl config use-context arn:aws:eks:us-west-2:469037892040:cluster/kognitos-stg; then
            echo "✓ Switched to kognitos-stg (AWS Profile: developer-stg)"
        fi
        ;;
    prd|prod|production)
        export AWS_PROFILE=developer-prod
        if check_aws_profile "$AWS_PROFILE" && kubectl config use-context arn:aws:eks:us-west-2:698547138858:cluster/kognitos-prod; then
            echo "✓ Switched to kognitos-prod (AWS Profile: developer-prod)"
        fi
        ;;
    local|transwarp)
        unset AWS_PROFILE
        if kubectl config use-context kind-voyager; then
            echo "✓ Switched to kind-voyager (local)"
        fi
        ;;
    status)
        echo "Current context: $(kubectl config current-context)"
        echo "Current AWS_PROFILE: ${AWS_PROFILE:-<not set>}"
        ;;
    *)
        echo "Usage: source $0 {dev|stg|staging|prd|prod|production|local|transwarp|status}"
        echo ""
        echo "Environments:"
        echo "  dev                      - Development cluster"
        echo "  stg, staging             - Staging cluster"
        echo "  prd, prod, production    - Production cluster"
        echo "  local, transwarp           - Local Kind cluster (transwarp)"
        echo "  status                   - Show current context and profile"
        echo ""
        echo "Current context: $(kubectl config current-context)"
        echo "Current AWS_PROFILE: ${AWS_PROFILE:-<not set>}"
        return 1
        ;;
esac
