#!/bin/bash

# Intellexa Development Setup Script
# This script sets up the complete development environment

set -e

echo "🚀 Setting up Intellexa Development Environment..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "✅ Please edit .env file with your API keys and configuration"
fi

# Start infrastructure services
echo "🐳 Starting infrastructure services (PostgreSQL, Neo4j, Redis)..."
docker-compose up -d postgres neo4j redis

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check if PostgreSQL is ready
echo "🔍 Checking PostgreSQL connection..."
until docker-compose exec -T postgres pg_isready -U intellexa; do
    echo "Waiting for PostgreSQL..."
    sleep 2
done

# Check if Neo4j is ready
echo "🔍 Checking Neo4j connection..."
until curl -f http://localhost:7474 > /dev/null 2>&1; do
    echo "Waiting for Neo4j..."
    sleep 2
done

# Check if Redis is ready
echo "🔍 Checking Redis connection..."
until docker-compose exec -T redis redis-cli ping; do
    echo "Waiting for Redis..."
    sleep 2
done

echo "✅ Infrastructure services are ready!"

# Setup backend
echo "🐍 Setting up Python backend..."
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Run database migrations/setup
echo "🗄️ Setting up databases..."
python -c "
import asyncio
from app.core.database import init_databases
asyncio.run(init_databases())
"

# Setup Neo4j schema
echo "🕸️ Setting up Neo4j schema..."
python -c "
import asyncio
from app.db.neo4j_schema import setup_neo4j_schema
from app.core.database import neo4j_conn

async def setup_schema():
    session = await neo4j_conn.get_session()
    await setup_neo4j_schema(session)
    await session.close()

asyncio.run(setup_schema())
"

cd ..

# Setup frontend
echo "⚛️ Setting up React frontend..."
cd frontend

# Install dependencies
echo "📦 Installing Node.js dependencies..."
npm install

cd ..

echo ""
echo "🎉 Intellexa development environment is ready!"
echo ""
echo "📋 Next steps:"
echo "1. Edit .env file with your API keys"
echo "2. Start backend: cd backend && source venv/bin/activate && uvicorn main:app --reload"
echo "3. Start frontend: cd frontend && npm run dev"
echo "4. Open http://localhost:3000 in your browser"
echo ""
echo "🔗 Useful URLs:"
echo "- Frontend: http://localhost:3000"
echo "- Backend API: http://localhost:8000"
echo "- API Docs: http://localhost:8000/docs"
echo "- Neo4j Browser: http://localhost:7474"
echo "- Redis Commander: http://localhost:8081 (if enabled)"
echo ""
echo "📚 For more information, see README.md"
