import os
from typing import List, Dict, Any, Optional
import redis
import time
import random
from datetime import datetime, timedelta
import psutil

from fastapi import FastAPI, HTTPException, Depends, status, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr

app = FastAPI(title="Microservice Backend", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", None)

# Redis connection with retry logic
def get_redis_client():
    max_retries = 5
    for i in range(max_retries):
        try:
            r = redis.Redis(
                host=REDIS_HOST,
                port=REDIS_PORT,
                password=REDIS_PASSWORD,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5
            )
            r.ping()  # Test connection
            return r
        except redis.ConnectionError:
            if i < max_retries - 1:
                time.sleep(2 ** i)  # Exponential backoff
            else:
                raise

# Global Redis client
redis_client = None

@app.on_event("startup")
async def startup_event():
    global redis_client
    redis_client = get_redis_client()
    print("✅ Backend started successfully")
    print(f"✅ Connected to Redis at {REDIS_HOST}:{REDIS_PORT}")

@app.on_event("shutdown")
async def shutdown_event():
    if redis_client:
        redis_client.close()
    print("🛑 Backend shutting down")

# Pydantic models
class User(BaseModel):
    id: Optional[int] = None
    name: str
    email: EmailStr
    status: str = "active"
    created_at: Optional[datetime] = None

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    status: str = "active"

class HealthStatus(BaseModel):
    status: Dict[str, str]
    timestamp: datetime
    uptime: int

class Metrics(BaseModel):
    uptime: int
    requests_per_minute: int
    memory_usage: float
    cache_hit_rate: float
    total_requests: int

# In-memory data store (with Redis fallback)
users_db = []
request_counts = []
start_time = time.time()

def get_users_from_cache() -> List[User]:
    """Get users from Redis cache or database"""
    try:
        cached_users = redis_client.get("users")
        if cached_users:
            return [User.parse_raw(user) for user in cached_users.split("|||")]
    except:
        pass
    return users_db

def cache_users(users: List[User]):
    """Cache users in Redis"""
    try:
        user_data = "|||".join(user.json() for user in users)
        redis_client.setex("users", 300, user_data)  # Cache for 5 minutes
    except:
        pass

def track_request():
    """Track requests for metrics"""
    now = time.time()
    request_counts.append(now)
    # Keep only requests from last minute
    request_counts[:] = [t for t in request_counts if now - t < 60]

def get_memory_usage() -> float:
    """Get current memory usage percentage"""
    return psutil.virtual_memory().percent

def get_cache_hit_rate() -> float:
    """Calculate cache hit rate"""
    try:
        info = redis_client.info()
        hits = info.get('keyspace_hits', 0)
        misses = info.get('keyspace_misses', 0)
        total = hits + misses
        return round((hits / total * 100), 2) if total > 0 else 0.0
    except:
        return 0.0

# API Routes
@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Check Redis connection
        redis_status = "healthy" if redis_client.ping() else "unhealthy"
    except:
        redis_status = "unhealthy"
    
    health_status = {
        "backend": "healthy",
        "redis": redis_status,
        "database": "healthy"  # Using in-memory store
    }
    
    return {
        "status": health_status,
        "timestamp": datetime.now().isoformat(),
        "uptime": int(time.time() - start_time)
    }

@app.get("/api/metrics")
async def get_metrics():
    """Get application metrics"""
    track_request()
    
    uptime = int(time.time() - start_time)
    requests_per_min = len(request_counts)
    
    return {
        "uptime": uptime,
        "requests_per_minute": requests_per_min,
        "memory_usage": get_memory_usage(),
        "cache_hit_rate": get_cache_hit_rate(),
        "total_requests": len(request_counts) + (uptime // 60) * len(request_counts)
    }

@app.get("/api/users", response_model=Dict[str, Any])
async def get_users():
    """Get all users with statistics"""
    track_request()
    
    users = get_users_from_cache()
    
    # Calculate statistics
    total = len(users)
    active = len([u for u in users if u.status == "active"])
    new_today = len([u for u in users if u.created_at and u.created_at.date() == datetime.now().date()])
    
    stats = {
        "total": total,
        "active": active,
        "newToday": new_today
    }
    
    return {
        "users": users,
        "stats": stats
    }

@app.post("/api/users", response_model=User)
async def create_user(user_data: UserCreate, background_tasks: BackgroundTasks):
    """Create a new user"""
    track_request()
    
    # Check if user already exists
    users = get_users_from_cache()
    if any(u.email == user_data.email for u in users):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    # Create new user
    new_id = max([u.id for u in users], default=0) + 1
    new_user = User(
        id=new_id,
        name=user_data.name,
        email=user_data.email,
        status=user_data.status,
        created_at=datetime.now()
    )
    
    users.append(new_user)
    
    # Update cache in background
    background_tasks.add_task(cache_users, users)
    
    return new_user

@app.put("/api/users/{user_id}", response_model=User)
async def update_user(user_id: int, user_data: UserCreate, background_tasks: BackgroundTasks):
    """Update a user"""
    track_request()
    
    users = get_users_from_cache()
    user_index = None
    
    for i, user in enumerate(users):
        if user.id == user_id:
            user_index = i
            break
    
    if user_index is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update user
    updated_user = User(
        id=user_id,
        name=user_data.name,
        email=user_data.email,
        status=user_data.status,
        created_at=users[user_index].created_at
    )
    
    users[user_index] = updated_user
    
    # Update cache in background
    background_tasks.add_task(cache_users, users)
    
    return updated_user

@app.delete("/api/users/{user_id}")
async def delete_user(user_id: int, background_tasks: BackgroundTasks):
    """Delete a user"""
    track_request()
    
    users = get_users_from_cache()
    original_length = len(users)
    
    users[:] = [u for u in users if u.id != user_id]
    
    if len(users) == original_length:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update cache in background
    background_tasks.add_task(cache_users, users)
    
    return {"message": "User deleted successfully"}

@app.get("/api/cache-stats")
async def get_cache_stats():
    """Get Redis cache statistics"""
    track_request()
    
    try:
        info = redis_client.info()
        return {
            "connected_clients": info.get('connected_clients', 0),
            "used_memory": info.get('used_memory_human', 'N/A'),
            "total_commands_processed": info.get('total_commands_processed', 0),
            "keyspace_hits": info.get('keyspace_hits', 0),
            "keyspace_misses": info.get('keyspace_misses', 0),
            "hit_rate": get_cache_hit_rate()
        }
    except:
        return {"error": "Redis not available"}

# Initialize with sample data
@app.on_event("startup")
async def init_data():
    """Initialize with sample data if empty"""
    global users_db
    
    try:
        # Try to get from cache first
        cached = redis_client.get("users")
        if cached:
            users_db = [User.parse_raw(user) for user in cached.split("|||")]
            return
    except:
        pass
    
    # Create sample data
    if not users_db:
        sample_users = [
            User(id=1, name="John Doe", email="john@example.com", status="active", created_at=datetime.now() - timedelta(days=30)),
            User(id=2, name="Jane Smith", email="jane@example.com", status="active", created_at=datetime.now() - timedelta(days=15)),
            User(id=3, name="Bob Johnson", email="bob@example.com", status="inactive", created_at=datetime.now() - timedelta(days=7)),
            User(id=4, name="Alice Brown", email="alice@example.com", status="active", created_at=datetime.now() - timedelta(days=1)),
            User(id=5, name="Charlie Wilson", email="charlie@example.com", status="active", created_at=datetime.now())
        ]
        
        users_db.extend(sample_users)
        cache_users(users_db)
        print("✅ Sample users initialized")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)