# Life OS v2.0 - Project Structure

## 📁 Root Directory (Clean)

Only essential configuration files remain in root:

```
/
├── .env                    # Environment variables (database paths, secrets)
├── .gitignore             # Git ignore patterns
├── docker-compose.yml     # Docker services configuration
├── CLAUDE.md              # Project instructions for Claude
├── README.md              # Main project documentation
└── STRUCTURE.md           # This file - project organization guide
```

## 📚 Organized Directories

### `/backend/` - Application Code
```
backend/
├── app/
│   ├── core/              # Core configuration (database, config, security)
│   ├── models/            # SQLAlchemy models (nodes, statements, etc.)
│   ├── schemas/           # Pydantic schemas
│   ├── pipeline/          # Document processing pipeline
│   │   ├── extract/       # Parsers (Apple Card, BofA, Wise, etc.)
│   │   ├── cluster/       # Clustering/identity resolution
│   │   └── orchestrator.py # Pipeline coordinator
│   ├── api/               # FastAPI routes
│   └── services/          # Business logic
└── tests/                 # Test files
```

### `/docs/` - Documentation
```
docs/
├── index.html                           # Interactive documentation (GitHub Pages)
├── document-artifacts-viewer.html       # Artifact viewer
├── README.md                            # Docs overview
│
├── CLAUDE-CODE-FILE-RULES.md           # File organization rules
├── QUICKSTART.md                        # Quick start guide
├── GITHUB_PAGES_SETUP.md               # GitHub Pages setup
├── FINAL_PROCESSING_REPORT.md          # Processing results
├── RESUMEN_FINAL.md                    # Spanish summary
├── SISTEMA_COMPLETO_PROCESAMIENTO.md   # Complete system documentation
├── SYSTEM_STATUS.md                    # Current system status
├── UPLOAD_REAL_DOCUMENTS.md            # Document upload guide
│
└── life-os-pipeline-detailed.bpmn      # BPMN diagram
```

### `/scripts/` - Executable Scripts
```
scripts/
├── init_database.py                 # Initialize database schema
├── organize_documents.py            # Organize uploaded documents
├── process_all_real_documents.py   # Process all documents
├── process_documents_complete.py   # Complete processing pipeline
├── test_system.py                  # System tests
├── github-setup.sh                 # GitHub repository setup
└── organize_docs.sh                # Documentation organizer
```

### `/data/` - Data Storage
```
data/
├── lifeos.db              # SQLite database (4,759 observations, 511 clusters)
├── uploads/               # User-uploaded documents (PDFs, CSVs)
├── artifacts/             # Processed artifacts
└── exports/               # Exported data
```

### `/logs/` - Log Files
```
logs/
├── full_processing.log
├── processing_all.log
└── processing_full.log
```

### `/fact-types/` - Domain Configurations
```
fact-types/
├── finance/
│   └── transaction.yaml   # Financial transaction fact-type
├── health/
│   └── .gitkeep
└── legal/
    └── .gitkeep
```

### `/frontend/` - Web Interface (Future)
```
frontend/
├── src/
├── public/
└── package.json
```

### `/docs-viewer/` - Documentation Viewers
```
docs-viewer/
└── [various HTML viewers]
```

## 🔧 Configuration Files

### `.env` - Environment Variables
```env
DATABASE_URL=sqlite+aiosqlite:///./data/lifeos.db
SYNC_DATABASE_URL=sqlite:///./data/lifeos.db
SECRET_KEY=dev-secret-key-change-in-production-12345
DEBUG=1
```

### `docker-compose.yml` - Services
- TimescaleDB (PostgreSQL with TimescaleDB extension)
- Redis (caching)
- MinIO (artifact storage)

## 📝 Key Design Decisions

### 1. Database Location
- **Path**: `./data/lifeos.db`
- **Why**: Keep data separate from code, easier to backup

### 2. Scripts in `/scripts/`
- **Why**: Executable scripts separate from library code
- **Usage**: `python scripts/process_documents_complete.py`

### 3. Documentation in `/docs/`
- **Why**: Organized docs, GitHub Pages ready
- **Access**: https://darwinqvo.github.io/life-os-v2-docs/

### 4. Logs in `/logs/`
- **Why**: Separate from code, easy to exclude from git
- **Rotation**: Can be cleared without affecting code

### 5. Fact-Types as YAML
- **Why**: Configuration over code, domain-agnostic
- **Location**: `/fact-types/{domain}/{type}.yaml`

## 🚀 Quick Start

### 1. Run the processing pipeline:
```bash
python scripts/process_documents_complete.py
```

### 2. View the documentation:
```bash
open docs/index.html
# or visit: https://darwinqvo.github.io/life-os-v2-docs/
```

### 3. Query the database:
```bash
sqlite3 data/lifeos.db
```

### 4. Start the backend server (future):
```bash
cd backend
uvicorn app.main:app --reload
```

## 📦 What Was Moved

### From Root → `/docs/`
- All `.md` documentation files
- BPMN diagram
- Processing reports

### From Root → `/scripts/`
- All `.py` scripts
- Shell scripts (`.sh`)

### From Root → `/data/`
- `lifeos.db` database file

### From Root → `/logs/`
- All `.log` files

### Removed
- `fact-types-finance-transaction.yaml` (duplicate, kept in `/fact-types/finance/transaction.yaml`)

## ✅ Benefits of This Structure

1. **Clean Root**: Only 5 essential files
2. **Logical Organization**: Code, docs, scripts, data all separated
3. **GitHub Pages Ready**: All docs in `/docs/` folder
4. **Easy Navigation**: Clear purpose for each directory
5. **Scalable**: Easy to add new domains, parsers, scripts
6. **Git-Friendly**: Logs and data excluded, docs included

## 🔍 Finding Things

| Looking for... | Check... |
|---------------|----------|
| How to use the system | `docs/QUICKSTART.md` |
| Database schema | `backend/app/models/` |
| How parsers work | `backend/app/pipeline/extract/` |
| Current system status | `docs/SYSTEM_STATUS.md` |
| Interactive documentation | `docs/index.html` |
| Processing scripts | `scripts/` |
| Logs | `logs/` |
| Real data | `data/lifeos.db` |

---

**Last Updated**: 2025-10-15 (Post-Reorganization)
**Status**: ✅ Fully Organized and Documented
