#!/bin/bash

# Life OS v2.0 - Database Initialization Script
# This script initializes the TimescaleDB database with the complete schema

set -e  # Exit on error

echo "🚀 Life OS v2.0 - Database Initialization"
echo "========================================"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Configuration
DB_CONTAINER="lifeos-db"
DB_USER="lifeos"
DB_NAME="lifeos"
SQL_FILE="backend/sql/01_init_schema.sql"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}❌ Docker is not running. Please start Docker first.${NC}"
    exit 1
fi

# Check if database container exists
if ! docker ps -a --format '{{.Names}}' | grep -q "^${DB_CONTAINER}$"; then
    echo -e "${YELLOW}⚠️  Database container not found. Starting services...${NC}"
    docker-compose up -d
    echo "Waiting for database to be ready..."
    sleep 10
fi

# Check if database container is running
if ! docker ps --format '{{.Names}}' | grep -q "^${DB_CONTAINER}$"; then
    echo -e "${YELLOW}⚠️  Database container is not running. Starting it...${NC}"
    docker-compose up -d timescaledb
    echo "Waiting for database to be ready..."
    sleep 10
fi

# Wait for database to be ready
echo "📊 Checking database connection..."
until docker exec $DB_CONTAINER pg_isready -U $DB_USER -d $DB_NAME > /dev/null 2>&1; do
    echo "Waiting for database..."
    sleep 2
done
echo -e "${GREEN}✅ Database is ready${NC}"

# Check if schema file exists
if [ ! -f "$SQL_FILE" ]; then
    echo -e "${RED}❌ Schema file not found: $SQL_FILE${NC}"
    exit 1
fi

# Run initialization SQL
echo "🔨 Initializing database schema..."
docker exec -i $DB_CONTAINER psql -U $DB_USER -d $DB_NAME < "$SQL_FILE"

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Database schema initialized successfully${NC}"
else
    echo -e "${RED}❌ Failed to initialize database schema${NC}"
    exit 1
fi

# Verify tables were created
echo ""
echo "📋 Verifying tables..."
TABLES=$(docker exec $DB_CONTAINER psql -U $DB_USER -d $DB_NAME -t -c "
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'public'
    AND table_type = 'BASE TABLE'
    ORDER BY table_name;
")

echo "$TABLES"

# Count tables
TABLE_COUNT=$(echo "$TABLES" | grep -v '^$' | wc -l | tr -d ' ')

if [ "$TABLE_COUNT" -ge 6 ]; then
    echo -e "${GREEN}✅ All core tables created (found $TABLE_COUNT tables)${NC}"
else
    echo -e "${YELLOW}⚠️  Expected at least 6 tables, found $TABLE_COUNT${NC}"
fi

# Verify TimescaleDB extension
echo ""
echo "⏰ Verifying TimescaleDB..."
docker exec $DB_CONTAINER psql -U $DB_USER -d $DB_NAME -c "SELECT extname, extversion FROM pg_extension WHERE extname = 'timescaledb';"

echo ""
echo -e "${GREEN}🎉 Database initialization complete!${NC}"
echo ""
echo "Next steps:"
echo "  1. Start the backend: cd backend && uvicorn app.main:app --reload"
echo "  2. Start the frontend: cd frontend && npm run dev"
echo "  3. Access API docs: http://localhost:8000/docs"
echo ""
