#!/bin/bash
# Backend startup script

echo "Starting Medical Diagnosis Backend..."

# Activate virtual environment
source backend/venv/bin/activate

# Run uvicorn from project root with correct module path
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
