# Intellexa Development Setup Script (PowerShell)
# This script sets up the complete development environment

Write-Host "🚀 Setting up Intellexa Development Environment..." -ForegroundColor Green

# Check if Docker is running
try {
    $null = docker info 2>$null
    Write-Host "✅ Docker is running" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker is not running. Please start Docker first." -ForegroundColor Red
    exit 1
}

# Check if .env file exists
if (-not (Test-Path ".env")) {
    Write-Host "📝 Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "✅ Please edit .env file with your API keys and configuration" -ForegroundColor Green
}

# Start infrastructure services
Write-Host "🐳 Starting infrastructure services (PostgreSQL, Neo4j, Redis)..." -ForegroundColor Yellow
docker-compose up -d postgres neo4j redis

# Wait for services to be ready
Write-Host "⏳ Waiting for services to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Check if PostgreSQL is ready
Write-Host "🔍 Checking PostgreSQL connection..." -ForegroundColor Yellow
$postgresReady = $false
for ($i = 0; $i -lt 30; $i++) {
    try {
        $null = docker-compose exec -T postgres pg_isready -U intellexa 2>$null
        $postgresReady = $true
        break
    } catch {
        Write-Host "Waiting for PostgreSQL... ($($i+1)/30)" -ForegroundColor Gray
        Start-Sleep -Seconds 2
    }
}

if (-not $postgresReady) {
    Write-Host "❌ PostgreSQL failed to start" -ForegroundColor Red
    exit 1
}

# Check if Neo4j is ready
Write-Host "🔍 Checking Neo4j connection..." -ForegroundColor Yellow
$neo4jReady = $false
for ($i = 0; $i -lt 30; $i++) {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:7474" -UseBasicParsing -TimeoutSec 2
        if ($response.StatusCode -eq 200) {
            $neo4jReady = $true
            break
        }
    } catch {
        Write-Host "Waiting for Neo4j... ($($i+1)/30)" -ForegroundColor Gray
        Start-Sleep -Seconds 2
    }
}

if (-not $neo4jReady) {
    Write-Host "❌ Neo4j failed to start" -ForegroundColor Red
    exit 1
}

# Check if Redis is ready
Write-Host "🔍 Checking Redis connection..." -ForegroundColor Yellow
$redisReady = $false
for ($i = 0; $i -lt 30; $i++) {
    try {
        $null = docker-compose exec -T redis redis-cli ping 2>$null
        if ($LASTEXITCODE -eq 0) {
            $redisReady = $true
            break
        }
    } catch {
        Write-Host "Waiting for Redis... ($($i+1)/30)" -ForegroundColor Gray
        Start-Sleep -Seconds 2
    }
}

if (-not $redisReady) {
    Write-Host "❌ Redis failed to start" -ForegroundColor Red
    exit 1
}

Write-Host "✅ Infrastructure services are ready!" -ForegroundColor Green

# Setup backend
Write-Host "🐍 Setting up Python backend..." -ForegroundColor Yellow
Set-Location backend

# Create virtual environment if it doesn't exist
if (-not (Test-Path "venv")) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Gray
    python -m venv venv
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Gray
& .\venv\Scripts\Activate.ps1

# Install dependencies
Write-Host "📦 Installing Python dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# Run database migrations/setup
Write-Host "🗄️ Setting up databases..." -ForegroundColor Yellow
python -c "
import asyncio
import sys
sys.path.append('.')
from app.core.database import init_databases
asyncio.run(init_databases())
"

# Setup Neo4j schema
Write-Host "🕸️ Setting up Neo4j schema..." -ForegroundColor Yellow
python -c "
import asyncio
import sys
sys.path.append('.')
from app.db.neo4j_schema import setup_neo4j_schema
from app.core.database import neo4j_conn

async def setup_schema():
    session = await neo4j_conn.get_session()
    await setup_neo4j_schema(session)
    await session.close()

asyncio.run(setup_schema())
"

Set-Location ..

# Setup frontend
Write-Host "⚛️ Setting up React frontend..." -ForegroundColor Yellow
Set-Location frontend

# Install dependencies
Write-Host "📦 Installing Node.js dependencies..." -ForegroundColor Yellow
npm install

Set-Location ..

Write-Host ""
Write-Host "🎉 Intellexa development environment is ready!" -ForegroundColor Green
Write-Host ""
Write-Host "📋 Next steps:" -ForegroundColor Cyan
Write-Host "1. Edit .env file with your API keys" -ForegroundColor White
Write-Host "2. Start backend: cd backend; .\venv\Scripts\Activate.ps1; uvicorn main:app --reload" -ForegroundColor White
Write-Host "3. Start frontend: cd frontend; npm run dev" -ForegroundColor White
Write-Host "4. Open http://localhost:3000 in your browser" -ForegroundColor White
Write-Host ""
Write-Host "🔗 Useful URLs:" -ForegroundColor Cyan
Write-Host "- Frontend: http://localhost:3000" -ForegroundColor White
Write-Host "- Backend API: http://localhost:8000" -ForegroundColor White
Write-Host "- API Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host "- Neo4j Browser: http://localhost:7474" -ForegroundColor White
Write-Host ""
Write-Host "📚 For more information, see README.md" -ForegroundColor Gray
