# ⚡ Life OS v2.0 - Quick Start Guide

**Get up and running in 5 minutes!**

---

## 🚀 Step 1: Start Infrastructure (1 min)

```bash
# Navigate to project
cd "/Users/darwinborges/Personal OS v2"

# Start all Docker services
docker-compose up -d

# Wait for services to be ready (~30 seconds)
echo "Waiting for services to start..."
sleep 30
```

**What this does:**
- Starts TimescaleDB (PostgreSQL + time-series)
- Starts Redis (caching)
- Starts MinIO (object storage)

---

## 🗄️ Step 2: Initialize Database (1 min)

```bash
# Run initialization script
./scripts/init-db.sh
```

**What this does:**
- Checks database connection
- Creates all 6 tables
- Sets up TimescaleDB hypertables
- Creates continuous aggregates
- Adds indexes and functions

**Expected output:**
```
🚀 Life OS v2.0 - Database Initialization
========================================
✅ Database is ready
🔨 Initializing database schema...
✅ Database schema initialized successfully
✅ All core tables created (found 6 tables)
🎉 Database initialization complete!
```

---

## ✅ Step 3: Verify Setup (1 min)

```bash
# Run verification script
./scripts/test-setup.sh
```

**What this checks:**
- ✅ Docker & Docker Compose installed
- ✅ Python 3.11+ installed
- ✅ Node.js 18+ installed
- ✅ All Docker services running
- ✅ Database tables created
- ✅ File structure correct
- ✅ Network ports accessible

---

## 🐍 Step 4: Start Backend (2 min)

```bash
# Navigate to backend
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Start development server
uvicorn app.main:app --reload
```

**Expected output:**
```
🚀 Starting Life OS v2.0 v2.0.0
📊 Environment: development
🗄️  Database: localhost:5432/lifeos
✅ Database initialized
INFO:     Uvicorn running on http://127.0.0.1:8000
```

---

## 🌐 Step 5: Access API (30 sec)

Open your browser:

1. **API Documentation:** http://localhost:8000/docs
2. **Health Check:** http://localhost:8000/health
3. **MinIO Console:** http://localhost:9001 (user: minioadmin, pass: minioadmin)

---

## 🧪 Step 6: Test the API

### Test 1: Health Check

```bash
curl http://localhost:8000/health
```

**Expected response:**
```json
{
  "status": "healthy",
  "app": "Life OS v2.0",
  "version": "2.0.0",
  "environment": "development"
}
```

### Test 2: Query Database

```bash
# Connect to database
docker exec -it lifeos-db psql -U lifeos -d lifeos

# List all tables
\dt

# Check nodes table
SELECT * FROM nodes;

# Exit
\q
```

---

## 📊 What You Have Now

✅ **Running Services:**
- TimescaleDB on port 5432
- Redis on port 6379
- MinIO on ports 9000 (API) & 9001 (Console)
- FastAPI on port 8000

✅ **Database:**
- 6 core tables created
- TimescaleDB hypertables active
- Continuous aggregates ready
- All indexes and functions installed

✅ **Backend:**
- FastAPI app running
- Auto-generated API docs
- Async database connection
- Health check endpoint

---

## 🎯 Next Steps

### Option 1: Explore the API

```bash
# Visit http://localhost:8000/docs
# Try the interactive API documentation
```

### Option 2: Continue Development

**Implement Pipeline:**
1. Create parsers in `backend/app/pipeline/extract/`
2. Add clustering logic in `backend/app/pipeline/cluster/`
3. Build reconciliation in `backend/app/pipeline/reconcile/`

**Add API Endpoints:**
1. Create routes in `backend/app/api/v1/`
2. Test with curl or Postman
3. View in API docs

### Option 3: Build Frontend

```bash
cd frontend

# Initialize React + TypeScript + Vite
npm create vite@latest . -- --template react-ts

# Install Material-UI
npm install @mui/material @emotion/react @emotion/styled

# Install other dependencies
npm install axios react-router-dom zustand @tanstack/react-query recharts

# Start development server
npm run dev

# Visit http://localhost:5173
```

---

## 🐛 Troubleshooting

### Problem: Docker services won't start

```bash
# Check if ports are in use
lsof -i :5432
lsof -i :6379
lsof -i :9000

# Stop and remove containers
docker-compose down

# Start fresh
docker-compose up -d
```

### Problem: Database initialization fails

```bash
# Check database logs
docker-compose logs timescaledb

# Manually run SQL
docker exec -i lifeos-db psql -U lifeos -d lifeos < backend/sql/01_init_schema.sql
```

### Problem: Backend won't start

```bash
# Check if database is ready
docker exec lifeos-db pg_isready -U lifeos

# Check environment variables
cat backend/.env

# Try running directly
cd backend
python -m uvicorn app.main:app --reload
```

### Problem: Port already in use

```bash
# Find process using port 8000
lsof -ti:8000

# Kill process (use with caution)
kill -9 $(lsof -ti:8000)

# Or use different port
uvicorn app.main:app --reload --port 8001
```

---

## 📚 Useful Commands

### Docker

```bash
# View all services
docker-compose ps

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Reset everything (⚠️ DELETES DATA)
docker-compose down -v
```

### Database

```bash
# Connect to database
docker exec -it lifeos-db psql -U lifeos -d lifeos

# Inside psql:
\dt               # List tables
\d nodes          # Describe nodes table
\df               # List functions
\dv               # List views
SELECT version(); # PostgreSQL version
```

### Backend

```bash
# Activate virtual environment
source venv/bin/activate

# Install new package
pip install package-name
pip freeze > requirements.txt

# Run tests
pytest

# Type checking
mypy app/

# Code formatting
black app/
```

---

## 🎉 Success Criteria

You're ready to develop when:

- ✅ All Docker services show "healthy" in `docker-compose ps`
- ✅ Database has 6+ tables in `\dt`
- ✅ Backend responds at http://localhost:8000/health
- ✅ API docs load at http://localhost:8000/docs
- ✅ MinIO console accessible at http://localhost:9001

---

## 📖 Additional Resources

- **Full README:** See [README.md](README.md)
- **Implementation Status:** See [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md)
- **System Specification:** See [life-os-v2-specification.md](life-os-v2-specification.md)
- **Quick Reference:** See [life-os-quick-reference.md](life-os-quick-reference.md)
- **API Documentation:** http://localhost:8000/docs (when running)

---

**Total Setup Time:** ~5 minutes

**You're ready to build! 🚀**
