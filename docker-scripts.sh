#!/bin/bash

# Docker management scripts for FastAPI Word Learning API

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to build the Docker image
build() {
    print_status "Building Docker image..."
    docker build -t fastapi-word-learning:latest .
    print_status "Docker image built successfully!"
}

# Function to start development environment
dev_up() {
    print_status "Starting development environment..."
    docker-compose up -d
    print_status "Development environment started!"
    print_status "API available at: http://localhost:8000"
    print_status "API docs available at: http://localhost:8000/docs"
    print_status "pgAdmin available at: http://localhost:5050 (with --profile dev)"
}

# Function to start development environment with pgAdmin
dev_up_full() {
    print_status "Starting development environment with pgAdmin..."
    docker-compose --profile dev up -d
    print_status "Development environment started!"
    print_status "API available at: http://localhost:8000"
    print_status "API docs available at: http://localhost:8000/docs"
    print_status "pgAdmin available at: http://localhost:5050"
}

# Function to stop development environment
dev_down() {
    print_status "Stopping development environment..."
    docker-compose down
    print_status "Development environment stopped!"
}

# Function to start production environment
prod_up() {
    print_status "Starting production environment..."
    if [ ! -f .env.production ]; then
        print_error "Production environment file (.env.production) not found!"
        print_warning "Please create .env.production with required environment variables."
        exit 1
    fi
    docker-compose -f docker-compose.prod.yml --env-file .env.production up -d
    print_status "Production environment started!"
}

# Function to stop production environment
prod_down() {
    print_status "Stopping production environment..."
    docker-compose -f docker-compose.prod.yml down
    print_status "Production environment stopped!"
}

# Function to view logs
logs() {
    local service=${1:-app}
    print_status "Showing logs for service: $service"
    docker-compose logs -f "$service"
}

# Function to run database migrations
migrate() {
    print_status "Running database migrations..."
    docker-compose exec app python migrate.py
    print_status "Database migrations completed!"
}

# Function to clean up Docker resources
cleanup() {
    print_warning "This will remove all stopped containers, unused networks, and dangling images."
    read -p "Are you sure? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_status "Cleaning up Docker resources..."
        docker system prune -f
        print_status "Cleanup completed!"
    else
        print_status "Cleanup cancelled."
    fi
}

# Function to show help
help() {
    echo "FastAPI Word Learning API - Docker Management Script"
    echo ""
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  build       Build the Docker image"
    echo "  dev-up      Start development environment"
    echo "  dev-up-full Start development environment with pgAdmin"
    echo "  dev-down    Stop development environment"
    echo "  prod-up     Start production environment"
    echo "  prod-down   Stop production environment"
    echo "  logs [service] Show logs for service (default: app)"
    echo "  migrate     Run database migrations"
    echo "  cleanup     Clean up Docker resources"
    echo "  help        Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 build"
    echo "  $0 dev-up"
    echo "  $0 logs app"
    echo "  $0 logs db"
}

# Main script logic
case "${1:-help}" in
    build)
        build
        ;;
    dev-up)
        dev_up
        ;;
    dev-up-full)
        dev_up_full
        ;;
    dev-down)
        dev_down
        ;;
    prod-up)
        prod_up
        ;;
    prod-down)
        prod_down
        ;;
    logs)
        logs "$2"
        ;;
    migrate)
        migrate
        ;;
    cleanup)
        cleanup
        ;;
    help|--help|-h)
        help
        ;;
    *)
        print_error "Unknown command: $1"
        help
        exit 1
        ;;
esac