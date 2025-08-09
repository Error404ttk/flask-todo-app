#!/bin/bash

# GitHub Upload Script for Flask Todo App
echo "🚀 Flask Todo App - GitHub Upload Script"
echo "========================================"

# Check if gh CLI is installed
if ! command -v gh &> /dev/null; then
    echo "❌ GitHub CLI (gh) is not installed."
    echo "   Install it from: https://cli.github.com/"
    echo ""
    echo "📝 Manual steps:"
    echo "1. Go to https://github.com"
    echo "2. Click 'New repository'"
    echo "3. Name: flask-todo-app"
    echo "4. Description: Simple Flask Todo App with Bootstrap UI - No authentication required"
    echo "5. Make it Public"
    echo "6. Don't add README (we already have one)"
    echo "7. Click 'Create repository'"
    echo ""
    echo "Then run these commands:"
    echo "git remote add origin https://github.com/YOUR_USERNAME/flask-todo-app.git"
    echo "git branch -M main"
    echo "git push -u origin main"
    exit 1
fi

# Create repository with gh CLI
echo "📦 Creating GitHub repository..."
gh repo create flask-todo-app \
  --public \
  --description "Simple Flask Todo App with Bootstrap UI - No authentication required" \
  --add-readme=false

# Add remote and push
echo "⬆️ Pushing to GitHub..."
git remote add origin https://github.com/$(gh api user --jq .login)/flask-todo-app.git
git branch -M main
git push -u origin main

echo "✅ Successfully uploaded to GitHub!"
echo "🌐 Repository URL: https://github.com/$(gh api user --jq .login)/flask-todo-app"