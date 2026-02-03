#!/bin/bash

# Quick Start Script for Endee RAG System
# This script sets up and runs the system automatically

echo "================================================"
echo "  Endee RAG System - Quick Start"
echo "================================================"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Step 1: Start Endee
echo "📦 Step 1: Starting Endee vector database..."
docker-compose up -d

# Wait for Endee to be ready
echo "⏳ Waiting for Endee to be ready..."
sleep 5

# Check if Endee is responding
if curl -s http://localhost:8080/api/v1/index/list > /dev/null 2>&1; then
    echo "✅ Endee is running!"
else
    echo "❌ Endee failed to start. Check logs with: docker-compose logs"
    exit 1
fi

# Step 2: Install Python dependencies
echo ""
echo "📦 Step 2: Installing Python dependencies..."
pip install -r requirements.txt

# Step 3: Run the system
echo ""
echo "🚀 Step 3: Running the RAG system..."
echo ""
python main.py --mode both --docs-dir ./sample_docs

echo ""
echo "================================================"
echo "  Setup Complete!"
echo "================================================"
echo ""
echo "To stop Endee: docker-compose down"
echo "To restart: docker-compose up -d"
echo ""
