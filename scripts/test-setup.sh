#!/bin/bash

# Life OS v2.0 - Setup Test Script
# Verifies that all components are properly configured

set -e

echo "🧪 Life OS v2.0 - Setup Verification"
echo "===================================="

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

PASSED=0
FAILED=0

# Test function
test_check() {
    local description=$1
    local command=$2

    echo -n "Testing: $description... "

    if eval "$command" > /dev/null 2>&1; then
        echo -e "${GREEN}✅ PASSED${NC}"
        ((PASSED++))
        return 0
    else
        echo -e "${RED}❌ FAILED${NC}"
        ((FAILED++))
        return 1
    fi
}

echo ""
echo "📦 Checking Prerequisites"
echo "=========================="

test_check "Docker installed" "docker --version"
test_check "Docker Compose installed" "docker-compose --version"
test_check "Python 3.11+ installed" "python3 --version | grep -E 'Python 3\.(11|12)'"
test_check "Node.js 18+ installed" "node --version | grep -E 'v(18|19|20)'"

echo ""
echo "🐳 Checking Docker Services"
echo "============================"

test_check "Docker daemon running" "docker info"
test_check "TimescaleDB container running" "docker ps | grep lifeos-db"
test_check "Redis container running" "docker ps | grep lifeos-redis"
test_check "MinIO container running" "docker ps | grep lifeos-minio"

echo ""
echo "🗄️ Checking Database"
echo "===================="

test_check "Database connection" "docker exec lifeos-db pg_isready -U lifeos"
test_check "TimescaleDB extension" "docker exec lifeos-db psql -U lifeos -d lifeos -t -c 'SELECT 1 FROM pg_extension WHERE extname = \"timescaledb\"' | grep 1"
test_check "Nodes table exists" "docker exec lifeos-db psql -U lifeos -d lifeos -t -c 'SELECT 1 FROM information_schema.tables WHERE table_name = \"nodes\"' | grep 1"
test_check "Statements table exists" "docker exec lifeos-db psql -U lifeos -d lifeos -t -c 'SELECT 1 FROM information_schema.tables WHERE table_name = \"statements\"' | grep 1"
test_check "Observations table exists" "docker exec lifeos-db psql -U lifeos -d lifeos -t -c 'SELECT 1 FROM information_schema.tables WHERE table_name = \"observations\"' | grep 1"

echo ""
echo "📁 Checking File Structure"
echo "==========================="

test_check "Backend directory exists" "[ -d backend ]"
test_check "Backend app directory exists" "[ -d backend/app ]"
test_check "SQL schema exists" "[ -f backend/sql/01_init_schema.sql ]"
test_check "Requirements.txt exists" "[ -f backend/requirements.txt ]"
test_check "Main.py exists" "[ -f backend/app/main.py ]"
test_check "Models directory exists" "[ -d backend/app/models ]"
test_check "Schemas directory exists" "[ -d backend/app/schemas ]"
test_check "Pipeline directory exists" "[ -d backend/app/pipeline ]"
test_check "Fact-types directory exists" "[ -d fact-types ]"
test_check "Finance fact-type exists" "[ -f fact-types/finance/transaction.yaml ]"

echo ""
echo "🔌 Checking Network Connectivity"
echo "================================="

test_check "TimescaleDB port accessible" "nc -z localhost 5432"
test_check "Redis port accessible" "nc -z localhost 6379"
test_check "MinIO API port accessible" "nc -z localhost 9000"
test_check "MinIO Console port accessible" "nc -z localhost 9001"

echo ""
echo "📊 Summary"
echo "=========="
echo -e "Passed: ${GREEN}$PASSED${NC}"
echo -e "Failed: ${RED}$FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}🎉 All checks passed! System is ready.${NC}"
    echo ""
    echo "Next steps:"
    echo "  1. Install backend dependencies: cd backend && pip install -r requirements.txt"
    echo "  2. Start backend: uvicorn app.main:app --reload"
    echo "  3. Access API: http://localhost:8000/docs"
    exit 0
else
    echo -e "${RED}⚠️  Some checks failed. Please review the errors above.${NC}"
    exit 1
fi
