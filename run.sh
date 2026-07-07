#!/bin/bash

# Multi-Agent Loan Approval System - Startup Script

set -e

echo "🏦 Multi-Agent Loan Approval System - Startup"
echo "=============================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "📝 Please edit .env and add your ANTHROPIC_API_KEY"
    echo ""
fi

# Check Python version
PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $PYTHON_VERSION"

# Check if venv exists, create if not
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
fi

# Activate venv
echo "✓ Activating virtual environment..."
source venv/bin/activate

# Install/upgrade dependencies
echo "📚 Installing dependencies..."
pip install -q -r requirements.txt

# Create data directory
mkdir -p data

# Initialize database
echo "🗄️  Initializing database..."
python -c "from api.database import init_database; init_database(); print('✓ Database initialized')"

echo ""
echo "=============================================="
echo "✅ System ready to start!"
echo ""
echo "To run the system, use:"
echo ""
echo "Terminal 1 - API Server:"
echo "  python api/main.py"
echo ""
echo "Terminal 2 - Streamlit UI:"
echo "  streamlit run ui/app.py"
echo ""
echo "API Documentation: http://localhost:8000/docs"
echo "Streamlit UI: http://localhost:8501"
echo ""
