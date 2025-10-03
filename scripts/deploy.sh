#!/bin/bash
# Automated deployment/rollback script for Secondhand Book Web App
# Aligns with Document 2's "Systematic Deployment" requirements

# --------------------------
# Configuration (Update These!)
# --------------------------
PROJECT_NAME="secondhand-book-app"
VERCEL_PROJECT_ID="your-vercel-project-id"  # Get from Vercel project settings
VERCEL_TOKEN="your-vercel-token"            # Get from Vercel Account Settings > Tokens
GITHUB_REPO="https://github.com/your-username/secondhand-book-app.git"  # Your repo URL

# --------------------------
# 1. Validate Input
# --------------------------
if [ $# -eq 0 ]; then
  echo "Error: No operation specified."
  echo "Usage: ./deploy.sh deploy [version] OR ./deploy.sh rollback [version]"
  exit 1
fi

OPERATION=$1
VERSION=$2

# --------------------------
# 2. Deployment Logic
# --------------------------
if [ "$OPERATION" = "deploy" ]; then
  # Check if version is provided
  if [ -z "$VERSION" ]; then
    echo "Error: No version specified for deployment."
    echo "Example: ./deploy.sh deploy v1.0.0"
    exit 1
  fi

  echo "=== Starting deployment of version: $VERSION ==="
  
  # Step 1: Pull the specified version from Git
  echo "Step 1/3: Pulling version $VERSION from Git..."
  git fetch origin tags/$VERSION
  git checkout tags/$VERSION
  if [ $? -ne 0 ]; then
    echo "Error: Failed to pull version $VERSION. Check if the Git tag exists."
    exit 1
  fi

  # Step 2: Build frontend (production-optimized)
  echo "Step 2/3: Building frontend code..."
  cd src/frontend
  npm install --production  # Install only production dependencies
  npm run build  # Generate optimized production build
  if [ $? -ne 0 ]; then
    echo "Error: Frontend build failed."
    exit 1
  fi
  cd ../../  # Return to project root

  # Step 3: Deploy to Vercel
  echo "Step 3/3: Deploying to Vercel..."
  vercel --prod --project $VERCEL_PROJECT_ID --token $VERCEL_TOKEN
  if [ $? -ne 0 ]; then
    echo "Error: Vercel deployment failed."
    exit 1
  fi

  echo "=== Deployment Success! ==="
  echo "App URL: https://$PROJECT_NAME.vercel.app"
  exit 0
fi

# --------------------------
# 3. Rollback Logic
# --------------------------
if [ "$OPERATION" = "rollback" ]; then
  # Check if version is provided
  if [ -z "$VERSION" ]; then
    echo "Error: No version specified for rollback."
    echo "Example: ./deploy.sh rollback v0.9.0"
    exit 1
  fi

  echo "=== Starting rollback to version: $VERSION ==="
  
  # Step 1: Switch to the target version
  echo "Step 1/2: Switching to version $VERSION..."
  git checkout tags/$VERSION
  if [ $? -ne 0 ]; then
    echo "Error: Failed to switch to version $VERSION. Check if the Git tag exists."
    exit 1
  fi

  # Step 2: Re-deploy the target version
  echo "Step 2/2: Re-deploying version $VERSION to Vercel..."
  vercel --prod --project $VERCEL_PROJECT_ID --token $VERCEL_TOKEN
  if [ $? -ne 0 ]; then
    echo "Error: Rollback deployment failed."
    exit 1
  fi

  echo "=== Rollback Success! ==="
  echo "App is now running version: $VERSION"
  exit 0
fi

# --------------------------
# 4. Invalid Operation
# --------------------------
echo "Error: Invalid operation '$OPERATION'."
echo "Only 'deploy' or 'rollback' is supported."
exit 1