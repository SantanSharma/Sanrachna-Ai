#!/bin/bash
# Start Backend Server

cd backend
source venv/bin/activate
echo "Starting FastAPI backend on http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
