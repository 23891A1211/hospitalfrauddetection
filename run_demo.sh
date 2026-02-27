#!/bin/bash

# Ayushman Bharat Fraud Detection - Quick Start Script

echo "🏥 Ayushman Bharat Fraud Detection System"
echo "=========================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.9 or higher."
    exit 1
fi

echo "✓ Python found: $(python3 --version)"

# Check Node
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 16 or higher."
    exit 1
fi

echo "✓ Node.js found: $(node --version)"
echo ""

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install Python dependencies"
    exit 1
fi

echo "✓ Python dependencies installed"
echo ""

# Generate demo data
echo "📊 Generating demo data..."
python scripts/generate_demo_data.py

if [ $? -ne 0 ]; then
    echo "❌ Failed to generate demo data"
    exit 1
fi

echo "✓ Demo data generated"
echo ""

# Install Node dependencies
echo "📦 Installing Node.js dependencies..."
cd frontend
npm install

if [ $? -ne 0 ]; then
    echo "❌ Failed to install Node.js dependencies"
    exit 1
fi

cd ..
echo "✓ Node.js dependencies installed"
echo ""

# Start backend in background
echo "🚀 Starting backend server..."
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
cd ..

echo "✓ Backend started (PID: $BACKEND_PID)"
echo "   API: http://localhost:8000"
echo "   Docs: http://localhost:8000/docs"
echo ""

# Wait for backend to start
echo "⏳ Waiting for backend to initialize..."
sleep 5

# Start frontend
echo "🚀 Starting frontend..."
cd frontend
npm start &
FRONTEND_PID=$!
cd ..

echo "✓ Frontend started (PID: $FRONTEND_PID)"
echo "   Dashboard: http://localhost:3000"
echo ""

echo "=========================================="
echo "✅ System is running!"
echo ""
echo "Next steps:"
echo "1. Open http://localhost:3000 in your browser"
echo "2. Go to 'Reports' tab and upload data/mock_claims.csv"
echo "3. Click 'Run Fraud Analysis' on Dashboard"
echo "4. Explore the results!"
echo ""
echo "To stop the system:"
echo "  kill $BACKEND_PID $FRONTEND_PID"
echo ""
echo "Press Ctrl+C to stop all services"
echo "=========================================="

# Wait for user interrupt
wait
