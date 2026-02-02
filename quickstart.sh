#!/bin/bash
# Quick start script for Endee RAG Document Assistant on macOS/Linux

set -e

echo "🚀 Endee RAG Document Assistant - Quick Start"
echo "=============================================="
echo ""

# Check Python
echo "1️⃣  Checking Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found"
    exit 1
fi
echo "✓ Python $(python3 --version | cut -d' ' -f2)"

# Check Docker
echo ""
echo "2️⃣  Checking Docker..."
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Install from: https://www.docker.com/"
    exit 1
fi
echo "✓ Docker is installed"

# Create virtual environment
echo ""
echo "3️⃣  Setting up Python environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

source venv/bin/activate
echo "✓ Virtual environment activated"

# Install dependencies
echo ""
echo "4️⃣  Installing Python dependencies..."
pip install -r endee/requirements.txt > /dev/null 2>&1
echo "✓ Dependencies installed"

# Setup .env
echo ""
echo "5️⃣  Setting up configuration..."
if [ ! -f "endee/.env" ]; then
    cp endee/.env.example endee/.env
    echo "✓ Created .env from template"
    echo ""
    echo "⚠️  IMPORTANT: Edit endee/.env and add your API keys:"
    echo "   - OPENAI_API_KEY or GEMINI_API_KEY"
    echo ""
    echo "Then run this script again."
    exit 0
else
    echo "✓ .env file already exists"
fi

# Start Endee
echo ""
echo "6️⃣  Starting Endee server..."
cd endee
if docker-compose ps | grep -q endee-server; then
    echo "✓ Endee already running"
else
    docker-compose up -d
    sleep 3
    echo "✓ Endee started"
fi

# Check Endee health
if ! curl -s http://localhost:8080/health > /dev/null; then
    echo "❌ Endee server not responding"
    echo "Check logs with: docker-compose logs endee"
    exit 1
fi
echo "✓ Endee server is healthy"

cd ..

# Ingest documents
echo ""
echo "7️⃣  Ingesting documents..."
python3 endee/ingest.py

# Start Streamlit
echo ""
echo "✅ Setup complete!"
echo ""
echo "🎉 Starting Streamlit web UI..."
echo ""
echo "You can now interact with the RAG system at: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the Streamlit server"
echo ""

cd endee
streamlit run app.py
