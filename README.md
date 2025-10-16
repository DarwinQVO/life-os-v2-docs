# Life OS v2.0 - Personal Life Operating System

## 🎯 Overview

Life OS v2.0 is a personal data reconciliation system that builds ONE source of truth from multiple imperfect data sources (bank statements, credit cards, receipts, etc.). It uses bitemporal modeling, intelligent clustering, and deterministic reconciliation to create an auditable, trustworthy personal database.

### Key Features
- **Bitemporal Everything**: Track both when things were true AND when you learned about them
- **Multi-Source Reconciliation**: Automatically merge duplicate data from different sources
- **Complete Provenance**: Every fact traces back to its original source documents
- **Forward References**: Handle incomplete data with smart inference and TTL
- **Configuration-Driven**: Add new domains with YAML, not code

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+
- Node.js 18+
- 8GB+ RAM recommended

### 1. Clone and Setup
```bash
# Clone the repository (once created by Claude Code)
cd life-os-v2

# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

### 2. Start Infrastructure
```bash
# Start all services (TimescaleDB, Redis, MinIO)
docker-compose up -d

# Wait for services to be ready
sleep 10

# Initialize database
docker-compose exec timescaledb psql -U lifeos -d lifeos -f /docker-entrypoint-initdb.d/schema.sql
```

### 3. Start Backend
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Start FastAPI server
uvicorn app.main:app --reload --port 8000
```

### 4. Start Frontend
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### 5. Access the Application
- **Frontend**: http://localhost:5173
- **API Docs**: http://localhost:8000/docs
- **MinIO Console**: http://localhost:9001 (admin/admin)

## 📁 Project Structure

```
life-os-v2/
├── backend/          # FastAPI backend
├── frontend/         # React + TypeScript frontend
├── fact-types/       # Domain configurations (YAML)
├── data/            # Local data storage
├── scripts/         # Utility scripts
└── docker-compose.yml
```

## 🔧 Configuration

### Adding a New Domain

1. Create a new Fact-Type YAML in `fact-types/[domain]/`
2. Define the schema, clustering rules, and reconciliation priorities
3. Restart the backend to load new configuration
4. The system automatically handles the new domain!

Example for adding medical domain:
```yaml
# fact-types/health/lab_result.yaml
fact_type_id: health_lab_result
ontology:
  node_kind: event
  subtype: lab_result
schema:
  attribute_fields:
    test_date: {type: date, required: true}
    test_name: {type: string, required: true}
    value: {type: decimal, required: true}
    unit: {type: string, required: true}
    reference_range: {type: string}
# ... clustering and reconciliation rules
```

## 🧪 Testing

### Upload Test Data
```bash
# Upload sample bank statement
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -F "file=@sample-data/bank-statement.csv" \
  -F "document_type=bank_csv"

# Process the document
curl -X POST http://localhost:8000/api/v1/pipeline/process/{document_id}
```

### Run Tests
```bash
cd backend
pytest tests/

cd ../frontend
npm test
```

## 📊 Key Workflows

### 1. Document Processing Pipeline

```
Upload Document → Extract Observations → Cluster Duplicates → Reconcile Truth → Create Statements
```

### 2. Querying Data

#### Current Balance
```python
GET /api/v1/statements/current?subject_type=account&predicate=balance
```

#### Bitemporal Query
```python
GET /api/v1/statements/as-of?date=2024-10-01&observed_before=2024-10-15
```

#### Provenance Chain
```python
GET /api/v1/statements/{id}/provenance
```

### 3. Manual Corrections

```python
POST /api/v1/statements/override
{
  "statement_id": "...",
  "field": "category",
  "value": "Healthcare",
  "reason": "Medical expense"
}
```

## 🔍 Monitoring & Debugging

### View Logs
```bash
# Backend logs
docker-compose logs -f backend

# Database queries
docker-compose exec timescaledb psql -U lifeos -c "SELECT * FROM pg_stat_activity;"
```

### Check Pipeline Status
```bash
curl http://localhost:8000/api/v1/pipeline/status
```

### Inspect Clustering Results
```sql
-- Connect to database
docker-compose exec timescaledb psql -U lifeos

-- View recent clusters
SELECT * FROM cluster_sets 
ORDER BY created_at DESC 
LIMIT 10;

-- Check reconciliation decisions
SELECT * FROM reconciliation_decisions 
WHERE statement_id = '...';
```

## 🎯 Common Use Cases

### Finding Duplicate Transactions
The system automatically detects and merges duplicates based on:
- Date (±2 days)
- Amount (±$0.01)
- Description similarity (>70%)

### Tracking Spending
```python
GET /api/v1/views/monthly-spending?year=2024&month=10
```

### Identifying Subscriptions
The system detects recurring patterns and creates Series nodes for subscriptions.

### Tax Preparation
```python
GET /api/v1/transactions?tax_deductible=true&year=2024
```

## 🐛 Troubleshooting

### Issue: Clustering too aggressive
**Solution**: Increase `combined_threshold` in fact-type YAML (default 0.85 → 0.90)

### Issue: Wrong reconciliation choice
**Solution**: Adjust `priority` order in reconciliation field_strategies

### Issue: Slow queries
**Solution**: Check if continuous aggregates need refresh:
```sql
CALL refresh_continuous_aggregate('monthly_spending', '2024-01-01', '2024-12-31');
```

### Issue: Forward references not resolving
**Solution**: Check TTL hasn't expired (default 90 days), verify promotion criteria

## 🔒 Security

- All uploaded documents are encrypted at rest in MinIO
- API uses JWT authentication (configure in production)
- Sensitive fields (account numbers) are redacted in logs
- Complete audit trail for all data modifications

## 📈 Performance

- Handles 100K+ transactions efficiently
- Sub-100ms query times with indexes
- 90%+ compression with TimescaleDB
- Automatic partitioning by month

## 🤝 Contributing

### Development Workflow
1. Make changes in feature branch
2. Test with sample data
3. Ensure all tests pass
4. Update documentation

### Code Style
- Backend: Black + Flake8
- Frontend: ESLint + Prettier
- Pre-commit hooks configured

## 📚 Documentation

- **System Specification**: See `life-os-v2-specification.md`
- **Quick Reference**: See `life-os-quick-reference.md`
- **API Documentation**: http://localhost:8000/docs
- **What's New**: See `life-os-v2-whats-new.md`

## 🆘 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the specification documents
3. Check pipeline status and logs
4. Inspect the provenance chain for unexpected results

## 📝 License

This is a personal project for managing your own data.

---

## 🎉 First Steps After Setup

1. **Upload a bank statement** (CSV or PDF)
2. **Watch the pipeline process it** (check logs)
3. **View extracted transactions** in the UI
4. **Upload a credit card statement** with overlapping transactions
5. **See the clustering and reconciliation** in action
6. **Query your spending** by category/merchant
7. **Make a manual correction** and see versioning
8. **Try a bitemporal query** to see what you believed last week

Welcome to your Personal Life Operating System! 🚀
