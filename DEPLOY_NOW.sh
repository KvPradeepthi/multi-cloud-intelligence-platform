#!/bin/bash
# Local Bootstrap & Verification Script - Multi-Cloud Intelligence Platform

set -e

echo "================================================================"
echo "  Multi-Cloud Intelligence Platform - Backend Bootstrap"
echo "================================================================"

cd backend

echo "1. Installing Python dependencies..."
pip install -r requirements.txt

if [ ! -f .env ]; then
  echo "2. Creating backend/.env from .env.example..."
  cp .env.example .env
fi

echo "3. Running backend test suite..."
FLASK_ENV=testing DATABASE_URL=sqlite:///:memory: python -m pytest tests -v

echo ""
echo "Setup complete. Configure backend/.env and run: python api.py"
