# Containerized-Microservice: Scalable Full-Stack Architecture
**A battle-tested microservice ecosystem deployed via Docker Compose.**

## Project Philosophy
**Containerized-Microservice** serves as a blueprint for modern, scalable application delivery. It demonstrates the coordination of multiple services—backend, frontend, cache, and reverse proxy—into a single orchestrated environment. This project highlights proficiency in **infrastructure-as-code** and **distributed systems**.

## Key Features
- **Full-Stack Orchestration**: Unified management of React frontend, Python backend, and Redis cache.
- **Reverse Proxy**: Nginx integration for secure routing and load balancing.
- **Health Monitoring**: Automated scripts to verify service status across all containers.
- **Fast Development**: Pre-configured Hot-Modue Replacement (HMR) for local development workflows.

## Tech Stack
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Nginx](https://img.shields.io/badge/Nginx-009639?logo=nginx&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?logo=redis&logoColor=white)

- **Docker Compose**: Service orchestration and environment isolation.
- **React**: Modern frontend with custom styling.
- **Python/FastAPI**: High-performance backend service.

## How I Built This / Challenges

### Service Discovery & Networking
Configuring the internal Docker network to allow seamless communication between the Python backend and Redis while keeping the database shielded from external traffic.

### Nginx Routing Complexities
Setting up the reverse proxy to correctly handle API paths vs frontend asset paths required fine-tuning the `nginx.conf` to avoid CORS issues and routing loops.

## Quick Start

### Prerequisites
- Docker & Docker Compose

### Installation & Run
```bash
# Clone the repository
git clone https://github.com/yourusername/antigravity-opencode.git
cd containerized-microservice

# Launch the entire stack
docker-compose up -d

# Verify health
./health-monitor.sh
```

### Usage
1. Access the frontend at `http://localhost:80`.
2. The backend API is automatically routed through `http://localhost/api`.
3. Use `docker-compose logs -f` to monitor real-time traffic.

## Project Structure
```
containerized-microservice/
├── backend/            # Python API services
├── frontend/           # React dashboard
├── nginx/              # Proxy configurations
└── docker-compose.yml  # Orchestration manifest
```

## Contributing
Suggestions for adding Kubernetes manifests are welcome.

---