#!/bin/bash

# Universal Login System - Setup Script
# This script automates the setup process

set -e

echo "=========================================="
echo "Universal Login System - Setup"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check prerequisites
echo "Checking prerequisites..."

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Python 3 is not installed. Please install Python 3.11+${NC}"
    exit 1
fi

if ! command -v node &> /dev/null; then
    echo -e "${RED}Node.js is not installed. Please install Node.js 18+${NC}"
    exit 1
fi

if ! command -v mysql &> /dev/null; then
    echo -e "${YELLOW}MySQL client not found. Make sure MySQL server is running.${NC}"
fi

echo -e "${GREEN}✓ Prerequisites check passed${NC}"
echo ""

# Backend setup
echo "=========================================="
echo "Setting up Backend..."
echo "=========================================="

cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo ""
    echo -e "${YELLOW}Creating .env file from .env.example${NC}"
    cp .env.example .env
    echo -e "${YELLOW}⚠️  Please edit backend/.env with your database credentials!${NC}"
    echo ""
    read -p "Press Enter after updating .env file..."
fi

# Run migrations
echo "Running database migrations..."
alembic upgrade head

# Seed database
echo "Seeding database with sample data..."
python seed.py

echo ""
echo -e "${GREEN}✓ Backend setup complete!${NC}"
echo ""

cd ..

# Frontend setup
echo "=========================================="
echo "Setting up Frontend..."
echo "=========================================="

cd frontend/universal-login-ui

# Install dependencies
echo "Installing Node.js dependencies..."
npm install --silent

echo ""
echo -e "${GREEN}✓ Frontend setup complete!${NC}"
echo ""

cd ../..

# Final instructions
echo "=========================================="
echo "Setup Complete! 🎉"
echo "=========================================="
echo ""
echo "To start the application:"
echo ""
echo "1. Start Backend (Terminal 1):"
echo "   cd backend"
echo "   source venv/bin/activate"
echo "   uvicorn app.main:app --reload"
echo ""
echo "2. Start Frontend (Terminal 2):"
echo "   cd frontend/universal-login-ui"
echo "   npm start"
echo ""
echo "3. Open browser:"
echo "   Frontend: http://localhost:4200"
echo "   Backend API: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "Test Credentials:"
echo "   Email: admin@example.com | Password: Admin@123"
echo "   Email: alice@example.com | Password: Alice@123"
echo ""
echo "=========================================="
