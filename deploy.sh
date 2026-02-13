#!/bin/bash
# ──────────────────────────────────────────────────────────────────────────────
# Build & Deploy to Google Cloud App Engine
#
# Prerequisites:
#   1. Install the Google Cloud SDK:  https://cloud.google.com/sdk/docs/install
#   2. Authenticate:  gcloud auth login
#   3. Set your project:  gcloud config set project YOUR_PROJECT_ID
#   4. Update API keys in backend/app.yaml before deploying
#
# Usage:
#   chmod +x deploy.sh
#   ./deploy.sh
# ──────────────────────────────────────────────────────────────────────────────

set -e  # Exit on any error

echo "══════════════════════════════════════════════════════════"
echo "  Image Transformation Service — Build & Deploy"
echo "══════════════════════════════════════════════════════════"

# ── Step 1: Build the React frontend ─────────────────────────────────────────
echo ""
echo "▸ Step 1/3: Building frontend..."
cd frontend
npm install
npm run build
echo "  ✓ Frontend built successfully"

# ── Step 2: Copy build output into backend/static ────────────────────────────
echo ""
echo "▸ Step 2/3: Copying frontend build to backend/static..."
cd ..
rm -rf backend/static
cp -r frontend/dist backend/static
echo "  ✓ Static files copied"

# ── Step 3: Deploy to App Engine ─────────────────────────────────────────────
echo ""
echo "▸ Step 3/3: Deploying to App Engine..."
cd backend
gcloud app deploy app.yaml --quiet
echo ""
echo "  ✓ Deployed successfully!"
echo ""

# ── Print the URL ────────────────────────────────────────────────────────────
PROJECT_ID=$(gcloud config get-value project 2>/dev/null)
echo "══════════════════════════════════════════════════════════"
echo "  Your app is live at:"
echo "  https://${PROJECT_ID}.appspot.com"
echo "══════════════════════════════════════════════════════════"
