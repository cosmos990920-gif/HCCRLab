#!/usr/bin/env bash
# Frontend build script for Render with memory optimization

set -o errexit

echo "🚀 Starting frontend build with memory optimization..."

# Set Node memory limit
export NODE_OPTIONS="--max_old_space_size=2048"

# Install dependencies with production flag
echo "📦 Installing dependencies..."
npm ci --production=false --prefer-offline --no-audit

# Build the application
echo "🔨 Building Vue application..."
npm run build

echo "✅ Frontend build complete!"
