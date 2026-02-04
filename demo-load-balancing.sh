#!/bin/bash

# Load balancing demo script

echo "⚖️  Demonstrating Load Balancing with Backend Scaling..."

# Start multiple backend instances
echo "🚀 Starting 3 backend instances..."
docker-compose up --scale backend=3 -d

# Wait for services to start
sleep 15

echo "🏥 Checking all backend instances..."
docker-compose ps backend

echo ""
echo "📊 Making test requests to demonstrate load balancing..."

for i in {1..10}; do
    echo "Request $i:"
    curl -s http://localhost:8000/api/health | jq '.timestamp' 2>/dev/null || echo "Request failed"
    sleep 1
done

echo ""
echo "📈 Viewing request distribution across containers..."
echo "Run 'docker-compose logs --tail=50 backend' to see logs from all instances"

echo ""
echo "🛑 To stop load balancer demo:"
echo "   docker-compose down"
echo ""
echo "🔧 To return to single instance:"
echo "   docker-compose up --scale backend=1 -d"