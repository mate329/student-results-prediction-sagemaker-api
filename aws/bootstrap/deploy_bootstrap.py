#!/usr/bin/env python3
"""
Bootstrap deployment script for GitHub Actions IAM role.
Run this once manually before setting up CI/CD pipeline.
"""
import subprocess
import sys
import os


def run_command(command, description):
    """Run a command and handle errors."""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        if result.stdout:
            print(result.stdout)
        return result
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed")
        print(f"Error: {e.stderr}")
        sys.exit(1)


def main():
    print("🚀 GitHub Actions Bootstrap Deployment")
    print("=" * 50)
    
    # Ensure we're in the aws directory
    if not os.path.exists("bootstrap.py"):
        print("❌ Please run this script from the aws/ directory")
        sys.exit(1)
    
    # Check if OIDC provider exists
    print("\n🔍 Checking GitHub OIDC provider...")
    try:
        subprocess.run(
            "aws iam get-open-id-connect-provider --open-id-connect-provider-arn arn:aws:iam::$(aws sts get-caller-identity --query Account --output text):oidc-provider/token.actions.githubusercontent.com",
            shell=True,
            check=True,
            capture_output=True
        )
        print("✅ GitHub OIDC provider already exists")
    except subprocess.CalledProcessError:
        print("📝 Creating GitHub OIDC provider...")
        run_command(
            "aws iam create-open-id-connect-provider --url https://token.actions.githubusercontent.com --client-id-list sts.amazonaws.com --thumbprint-list 6938fd4d98bab03faadb97b34396831e3780aea1",
            "Creating GitHub OIDC provider"
        )
    
    # Deploy bootstrap stack
    run_command(
        "cdk deploy GitHubActionsBootstrapStack --app 'python bootstrap.py' --require-approval never",
        "Deploying GitHub Actions Bootstrap Stack"
    )
    
    # Get the role ARN
    result = run_command(
        "aws cloudformation describe-stacks --stack-name GitHubActionsBootstrapStack --query 'Stacks[0].Outputs[?OutputKey==`GitHubActionsRoleArn`].OutputValue' --output text",
        "Getting GitHub Actions Role ARN"
    )
    
    role_arn = result.stdout.strip()
    
    print("\n🎉 Bootstrap deployment completed!")
    print("=" * 50)
    print(f"📋 GitHub Actions Role ARN: {role_arn}")
    print("\n📝 Next steps:")
    print("1. Add this role ARN to GitHub repository secrets as 'AWS_ROLE_ARN'")
    print("2. Update your GitHub Actions workflow to use this role")
    print("3. Deploy your main stack via CI/CD pipeline")
    print("\n🔗 GitHub repository settings:")
    print("   Settings → Secrets and variables → Actions → New repository secret")
    print("   Name: AWS_ROLE_ARN")
    print(f"   Value: {role_arn}")


if __name__ == "__main__":
    main()