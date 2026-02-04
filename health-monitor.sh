#!/bin/bash

# Health monitoring script

echo "🏥 Microservice Health Monitor"
echo "================================"

# Function to check service health
check_service() {
    local service_name=$1
    local url=$2
    local container=$3
    
    echo -n "🔍 $service_name: "
    
    if docker-compose ps $container | grep -q "Up"; then
        if curl -f -s $url > /dev/null 2>&1; then
            echo "✅ Healthy"
            return 0
        else
            echo "⚠️  Container up but service not responding"
            return 1
        fi
    else
        echo "❌ Container not running"
        return 1
    fi
}

# Function to show container stats
show_stats() {
    echo ""
    echo "📊 Container Statistics:"
    echo "======================"
    
    docker-compose ps
    
    echo ""
    echo "🔍 Resource Usage:"
    echo "==================="
    
    for container in frontend backend redis; do
        echo -n "$container: "
        docker stats --no-stream --format "table {{.CPUPerc}} {{.MemUsage}} {{.NetIO}}" $(docker-compose ps -q $container) 2>/dev/null | tail -n 1
    done
}

# Function to check Redis specific health
check_redis() {
    echo ""
    echo "🔍 Redis Details:"
    echo "=================="
    
    if docker-compose ps redis | grep -q "Up"; then
        echo "Connected clients: $(docker-compose exec -T redis redis-cli --raw client list | wc -l)"
        echo "Memory usage: $(docker-compose exec -T redis redis-cli info memory | grep 'used_memory_human' | cut -d: -f2 | tr -d '\r')"
        echo "Keys in database: $(docker-compose exec -T redis redis-cli dbsize)"
    else
        echo "Redis is not running"
    fi
}

# Function to show API metrics
show_api_metrics() {
    echo ""
    echo "📊 API Metrics:"
    echo "================"
    
    if curl -s http://localhost:8000/api/metrics > /dev/null 2>&1; then
        curl -s http://localhost:8000/api/metrics | jq . 2>/dev/null || curl -s http://localhost:8000/api/metrics
    else
        echo "Backend API not responding"
    fi
}

# Function to show recent logs
show_logs() {
    local lines=${1:-20}
    echo ""
    echo "📝 Recent Logs (last $lines lines):"
    echo "==================================="
    
    echo "--- Frontend ---"
    docker-compose logs --tail=$lines frontend
    
    echo ""
    echo "--- Backend ---"
    docker-compose logs --tail=$lines backend
    
    echo ""
    echo "--- Redis ---"
    docker-compose logs --tail=$lines redis
}

# Check all services
echo "Checking Service Health:"
echo "======================="
check_service "Frontend (Nginx)" "http://localhost/health" "frontend"
check_service "Backend API" "http://localhost:8000/api/health" "backend"
check_service "Redis Cache" "redis://localhost" "redis"

# Show statistics
show_stats
check_redis
show_api_metrics

echo ""
echo "🔧 Additional Commands:"
echo "  ./health-monitor.sh logs 50     # Show last 50 log lines"
echo "  docker-compose logs -f        # Follow logs in real-time"
echo "  docker-compose exec backend bash # Access backend container"
echo "  docker-compose exec redis redis-cli # Access Redis CLI"