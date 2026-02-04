#!/bin/bash

# Containerized Microservice Setup Script

echo "🚀 Setting up Containerized Microservice Application..."

# Check Docker and Docker Compose
if ! command -v docker &> /dev/null; then
    echo "❌ Error: Docker is not installed"
    echo "   Install Docker from https://docs.docker.com/get-docker/"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Error: Docker Compose is not installed"
    echo "   Install Docker Compose from https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker and Docker Compose are available"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit .env file and set your Redis password"
fi

# Create redis directory if it doesn't exist
mkdir -p redis

# Create nginx directory if it doesn't exist
mkdir -p nginx

# Build and start services
echo "🔨 Building Docker images..."
docker-compose build

echo "🚀 Starting services..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check service health
echo "🏥 Checking service health..."

# Check Redis
if docker-compose exec -T redis redis-cli ping &> /dev/null; then
    echo "✅ Redis is healthy"
else
    echo "❌ Redis is not responding"
fi

# Check Backend
if curl -f http://localhost:8000/api/health &> /dev/null; then
    echo "✅ Backend is healthy"
else
    echo "⚠️  Backend is still starting..."
fi

# Check Frontend
if curl -f http://localhost/health &> /dev/null; then
    echo "✅ Frontend is healthy"
else
    echo "⚠️  Frontend is still starting..."
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "📊 Application URLs:"
echo "   Frontend: http://localhost"
echo "   Backend API: http://localhost:8000"
echo "   API Documentation: http://localhost:8000/docs"
echo ""
echo "🛠️  Useful Commands:"
echo "   View logs: docker-compose logs -f"
echo "   Stop services: docker-compose down"
echo "   Scale backend: docker-compose up --scale backend=3"
echo "   View container status: docker-compose ps"
echo ""
echo "📖 For more information, see README.md"