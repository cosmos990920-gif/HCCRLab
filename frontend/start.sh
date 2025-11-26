#!/usr/bin/env bash
# Frontend start script for production

set -o errexit

echo "🚀 Starting frontend server..."

# Check if dist directory exists
if [ ! -d "dist" ]; then
    echo "❌ Error: dist directory not found. Please run build first."
    exit 1
fi

# Use serve to host static files
echo "📦 Serving static files from dist/"
npx serve -s dist -l $PORT

echo "✅ Frontend server started!"
