# CLAUDE CODE INSTRUCTIONS: Life OS v2.0 Implementation

## 🎯 PROJECT OVERVIEW

You are building **Life OS v2.0**, a Personal Life Operating System that reconciles multiple imperfect data sources into one auditable source of truth. The system has two layers:
1. **Objective Layer**: Build truth once (slow, careful, auditable)
2. **Representation Layer**: Query infinitely (fast, flexible, personalized)

### Core Architecture Documents (Already Provided)
- `life-os-v2-specification.md`: Complete system specification
- `life-os-quick-reference.md`: Quick reference and cheat sheet
- `life-os-v2-whats-new.md`: What changed from v1 to v2

## 🚀 IMPLEMENTATION PRIORITIES

### Phase 1: Finance Domain First
Start with finance (bank transactions, statements) as the first domain, but build the architecture to support ALL domains from day 1.

### Complete System, Not MVP
Build the FULL system with all v2.0 features:
- Complete 4-phase pipeline (Normalize → Extract → Cluster → Reconcile)
- Bitemporal support on everything
- Forward references with TTL
- Full provenance chain
- Configuration-driven (YAML)

## 🏗️ TECHNOLOGY STACK

### Database: TimescaleDB (PostgreSQL Extension)
```yaml
Why: 
  - Native bitemporal support
  - 20x better insert performance than vanilla PostgreSQL
  - Hypertables for automatic time partitioning
  - Continuous aggregates for incremental materialized views
  - 90%+ compression
```

### Backend: FastAPI + Python 3.11+
```yaml
Core Libraries:
  - fastapi[all]: Web framework with async support
  - pydantic: Data validation (for Fact-Type schemas)
  - sqlalchemy: ORM with async support
  - asyncpg: Async PostgreSQL driver
  - pyyaml: YAML configuration parsing
  - python-multipart: File upload handling
  - pypdf2/pdfplumber: PDF parsing
  - pandas: CSV/data manipulation
  - redis: Caching
  - minio: S3-compatible artifact storage
```

### Frontend: React + TypeScript + Vite
```yaml
Core Libraries:
  - react 18+: UI framework
  - typescript: Type safety
  - @mui/material: UI components
  - recharts: Charts and visualizations
  - @tanstack/react-query: Server state management
  - zustand: Client state management
  - axios: API calls
  - react-router-dom: Routing
  - dayjs: Date manipulation
```

## 📁 PROJECT STRUCTURE

```
life-os-v2/
├── docker-compose.yml          # All services configuration
├── .env                        # Environment variables
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── alembic.ini            # Database migrations config
│   ├── alembic/               # Migration files
│   │   └── versions/
│   │
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py           # FastAPI app entry point
│   │   │
│   │   ├── core/             # Core configuration
│   │   │   ├── config.py     # Settings management
│   │   │   ├── database.py   # Database connection
│   │   │   └── security.py   # Auth/security
│   │   │
│   │   ├── models/           # SQLAlchemy models
│   │   │   ├── __init__.py
│   │   │   ├── nodes.py      # Entity, Event, Series
│   │   │   ├── statements.py # AttributeFact, RelationshipFact
│   │   │   ├── observations.py
│   │   │   ├── clusters.py
│   │   │   └── reconciliation.py
│   │   │
│   │   ├── schemas/          # Pydantic models
│   │   │   ├── __init__.py
│   │   │   ├── base.py       # Base schemas
│   │   │   ├── nodes.py
│   │   │   ├── statements.py
│   │   │   └── fact_types.py # Fact-Type configuration schema
│   │   │
│   │   ├── pipeline/         # 4-phase processing pipeline
│   │   │   ├── __init__.py
│   │   │   ├── orchestrator.py  # Main pipeline controller
│   │   │   ├── normalize/       # Phase 0
│   │   │   │   ├── __init__.py
│   │   │   │   ├── base.py
│   │   │   │   └── finance.py
│   │   │   ├── extract/         # Phase 1
│   │   │   │   ├── __init__.py
│   │   │   │   ├── base.py
│   │   │   │   ├── pdf_parser.py
│   │   │   │   ├── csv_parser.py
│   │   │   │   └── finance_parser.py
│   │   │   ├── cluster/         # Phase 2
│   │   │   │   ├── __init__.py
│   │   │   │   ├── base.py
│   │   │   │   ├── identity_resolver.py
│   │   │   │   └── similarity.py
│   │   │   └── reconcile/       # Phase 3
│   │   │       ├── __init__.py
│   │   │       ├── base.py
│   │   │       ├── strategies.py
│   │   │       └── decision_maker.py
│   │   │
│   │   ├── api/              # FastAPI routes
│   │   │   ├── __init__.py
│   │   │   ├── deps.py       # Dependencies
│   │   │   ├── v1/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── nodes.py
│   │   │   │   ├── statements.py
│   │   │   │   ├── documents.py
│   │   │   │   ├── pipeline.py
│   │   │   │   └── views.py
│   │   │   └── router.py
│   │   │
│   │   ├── services/         # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── node_service.py
│   │   │   ├── statement_service.py
│   │   │   ├── document_service.py
│   │   │   └── view_service.py
│   │   │
│   │   └── fact_types/       # Domain configurations
│   │       ├── __init__.py
│   │       └── loader.py     # YAML loader
│   │
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py
│       └── test_pipeline.py
│
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── index.html
│   │
│   ├── src/
│   │   ├── main.tsx         # Entry point
│   │   ├── App.tsx          # Main app component
│   │   ├── vite-env.d.ts
│   │   │
│   │   ├── components/      # Reusable components
│   │   │   ├── Layout/
│   │   │   ├── DataTable/
│   │   │   ├── Charts/
│   │   │   ├── Timeline/
│   │   │   └── Provenance/
│   │   │
│   │   ├── views/           # Main views/pages
│   │   │   ├── Dashboard/
│   │   │   ├── Transactions/
│   │   │   ├── Entities/
│   │   │   ├── Documents/
│   │   │   └── Reconciliation/
│   │   │
│   │   ├── hooks/           # Custom React hooks
│   │   │   ├── useNodes.ts
│   │   │   ├── useStatements.ts
│   │   │   └── useBitemporal.ts
│   │   │
│   │   ├── services/        # API service layer
│   │   │   ├── api.ts       # Axios config
│   │   │   ├── nodes.ts
│   │   │   └── statements.ts
│   │   │
│   │   ├── store/           # Zustand state management
│   │   │   ├── index.ts
│   │   │   └── slices/
│   │   │
│   │   ├── types/           # TypeScript types
│   │   │   ├── index.ts
│   │   │   ├── nodes.ts
│   │   │   └── statements.ts
│   │   │
│   │   └── utils/           # Utility functions
│   │       ├── dates.ts
│   │       └── formatters.ts
│   │
│   └── public/
│       └── vite.svg
│
├── fact-types/              # YAML domain configurations
│   ├── finance/
│   │   ├── transaction.yaml
│   │   ├── merchant.yaml
│   │   └── account.yaml
│   ├── health/
│   │   └── .gitkeep
│   └── legal/
│       └── .gitkeep
│
├── data/                    # Local data storage
│   ├── uploads/            # User uploaded documents
│   ├── artifacts/          # Processed artifacts
│   └── exports/            # Exported data
│
└── scripts/
    ├── init-db.sh         # Database initialization
    └── seed-data.py       # Sample data seeding
```

## 🗄️ DATABASE SCHEMA

### Core Tables (Unified for All Domains)

```sql
-- 1. NODES: All entities, events, and series
CREATE TABLE nodes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    node_type VARCHAR(20) NOT NULL CHECK (node_type IN ('entity', 'event', 'series')),
    subtype VARCHAR(100) NOT NULL,  -- e.g., 'transaction', 'merchant', 'doctor'
    status VARCHAR(20) NOT NULL DEFAULT 'verified' CHECK (status IN ('verified', 'inferred', 'deleted')),
    external_id VARCHAR(255),
    
    -- Snapshot for performance (derived from statements)
    snapshot JSONB,
    snapshot_version INT DEFAULT 0,
    
    -- Merge/split tracking
    merged_from UUID[],
    superseded_by UUID,
    
    -- Metadata
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    
    INDEXES:
    - idx_nodes_type_subtype ON (node_type, subtype)
    - idx_nodes_external_id ON (external_id) WHERE external_id IS NOT NULL
    - idx_nodes_status ON (status) WHERE status != 'deleted'
);

-- 2. STATEMENTS: All facts (attributes and relationships)
CREATE TABLE statements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    statement_type VARCHAR(20) NOT NULL CHECK (statement_type IN ('attribute_fact', 'relationship_fact')),
    
    -- Subject (what the statement is about)
    subject_id UUID NOT NULL REFERENCES nodes(id),
    predicate VARCHAR(100) NOT NULL,  -- e.g., 'amount', 'merchant_name', 'paid_for'
    
    -- Value (for attributes) or Target (for relationships)
    object JSONB,  -- For attribute_fact: the value with type info
    target_id UUID REFERENCES nodes(id),  -- For relationship_fact: the target node
    
    -- Qualifiers (additional context)
    qualifiers JSONB,  -- e.g., {"currency": "USD", "confidence": 0.95}
    
    -- Bitemporal (CRITICAL!)
    valid_from TIMESTAMPTZ NOT NULL,
    valid_to TIMESTAMPTZ,  -- NULL means currently valid
    observed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    -- Quality & Provenance
    confidence DECIMAL(3,2) DEFAULT 1.0 CHECK (confidence BETWEEN 0 AND 1),
    provenance JSONB NOT NULL,  -- {"observation_ids": [...], "reconciliation_id": ...}
    reconciliation_decision_id UUID,
    
    -- Status tracking
    status VARCHAR(20) DEFAULT 'current' CHECK (status IN ('current', 'superseded', 'disputed')),
    superseded_by UUID REFERENCES statements(id),
    
    -- Metadata
    created_at TIMESTAMPTZ DEFAULT NOW(),
    
    INDEXES:
    - idx_statements_subject ON (subject_id)
    - idx_statements_predicate ON (predicate)
    - idx_statements_target ON (target_id) WHERE target_id IS NOT NULL
    - idx_statements_valid ON (valid_from, valid_to)
    - idx_statements_temporal ON (subject_id, predicate, valid_from DESC)
    - idx_statements_bitemporal ON (observed_at, valid_from)
);

-- 3. OBSERVATIONS: What sources claimed (immutable)
CREATE TABLE observations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    artifact_id UUID NOT NULL,
    source_type VARCHAR(50) NOT NULL,  -- e.g., 'bank_pdf', 'tiller_csv'
    
    -- What was claimed
    claimed_fact_type VARCHAR(100) NOT NULL,  -- e.g., 'finance_transaction'
    payload JSONB NOT NULL,  -- Raw extracted data
    
    -- Extraction metadata
    confidence DECIMAL(3,2) DEFAULT 1.0,
    extraction_method VARCHAR(50),  -- e.g., 'ocr', 'api', 'manual'
    extraction_metadata JSONB,  -- OCR confidence, parser version, etc.
    
    -- Immutable
    observed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    INDEXES:
    - idx_observations_artifact ON (artifact_id)
    - idx_observations_fact_type ON (claimed_fact_type)
    - idx_observations_observed ON (observed_at DESC)
);

-- 4. DOCUMENT_ARTIFACTS: Source files
CREATE TABLE document_artifacts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    filename VARCHAR(255) NOT NULL,
    file_type VARCHAR(50) NOT NULL,
    storage_location VARCHAR(500) NOT NULL,  -- MinIO path
    file_hash VARCHAR(64) NOT NULL,  -- SHA-256
    file_size BIGINT,
    
    -- Source metadata
    source_system VARCHAR(50),  -- e.g., 'manual_upload', 'bank_api'
    source_metadata JSONB,  -- API response, email headers, etc.
    
    -- Processing status
    processing_status VARCHAR(20) DEFAULT 'pending',
    processed_at TIMESTAMPTZ,
    error_message TEXT,
    
    uploaded_at TIMESTAMPTZ DEFAULT NOW(),
    
    INDEXES:
    - idx_artifacts_hash ON (file_hash)
    - idx_artifacts_status ON (processing_status)
);

-- 5. CLUSTER_SETS: Identity resolution
CREATE TABLE cluster_sets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    cluster_type VARCHAR(50) NOT NULL,  -- 'entity', 'event', 'relationship'
    fact_type VARCHAR(100) NOT NULL,
    
    -- Clustered items
    observation_ids UUID[] NOT NULL,
    
    -- Clustering decision
    similarity_scores JSONB,  -- Pairwise scores
    combined_score DECIMAL(3,2),
    clustering_method VARCHAR(50),
    
    -- Result
    canonical_node_id UUID REFERENCES nodes(id),
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    
    INDEXES:
    - idx_clusters_node ON (canonical_node_id)
    - idx_clusters_type ON (cluster_type, fact_type)
);

-- 6. RECONCILIATION_DECISIONS: How truth was built
CREATE TABLE reconciliation_decisions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    statement_id UUID REFERENCES statements(id),
    
    -- Input observations
    observation_ids UUID[] NOT NULL,
    cluster_set_id UUID REFERENCES cluster_sets(id),
    
    -- Decision process
    field_decisions JSONB NOT NULL,  -- Per-field reconciliation details
    strategy_used VARCHAR(50),  -- 'priority', 'recency', 'consensus', etc.
    tie_breaker JSONB,  -- How ties were broken
    
    -- Validation
    validation_results JSONB,
    manual_override BOOLEAN DEFAULT FALSE,
    override_reason TEXT,
    
    decided_at TIMESTAMPTZ DEFAULT NOW(),
    
    INDEXES:
    - idx_decisions_statement ON (statement_id)
);

-- TimescaleDB Hypertables for time-series optimization
SELECT create_hypertable('statements', 'valid_from', 
    chunk_time_interval => INTERVAL '1 month',
    if_not_exists => TRUE);

SELECT create_hypertable('observations', 'observed_at',
    chunk_time_interval => INTERVAL '1 month', 
    if_not_exists => TRUE);

-- Continuous Aggregates for common queries
CREATE MATERIALIZED VIEW monthly_spending
WITH (timescaledb.continuous) AS
SELECT 
    time_bucket('1 month', s.valid_from) AS month,
    n.subtype as category,
    SUM((s.object->>'amount')::DECIMAL) as total,
    COUNT(*) as transaction_count
FROM statements s
JOIN nodes n ON s.subject_id = n.id
WHERE n.node_type = 'event' 
    AND n.subtype = 'transaction'
    AND s.predicate = 'amount'
GROUP BY month, category;
```

## ⚙️ IMPLEMENTATION STEPS

### Step 1: Environment Setup
1. Create docker-compose.yml with:
   - TimescaleDB (PostgreSQL with TimescaleDB extension)
   - Redis for caching
   - MinIO for artifact storage
2. Initialize database with schema
3. Set up Alembic for migrations

### Step 2: Backend Core
1. Create Pydantic models for all 5 primitives
2. Create SQLAlchemy models matching the schema
3. Implement CRUD operations for each model
4. Set up FastAPI with proper project structure

### Step 3: Finance Domain Implementation
1. Create finance Fact-Type YAMLs:
   - transaction.yaml (Event)
   - merchant.yaml (Entity)
   - account.yaml (Entity)
2. Build PDF parser for bank statements
3. Build CSV parser for transaction exports

### Step 4: Pipeline Implementation
Build the 4-phase pipeline:

#### Phase 0: Normalize
- Timestamps → UTC
- Currency normalization
- Text cleaning (merchant names)

#### Phase 1: Extract
- Parse documents → Observations
- Store in document_artifacts and observations tables

#### Phase 2: Cluster (Identity Resolution)
```python
# Clustering configuration for transactions
identity_signals:
  - field: date
    tolerance: 2_days
    weight: 0.3
    required: true
  - field: amount
    tolerance: 0.01  # 1 cent
    weight: 0.4
    required: true
  - field: merchant
    method: fuzzy_match
    threshold: 0.8
    weight: 0.3

combined_threshold: 0.85
```

#### Phase 3: Reconcile
Implement the hierarchy:
1. Priority (bank > manual > inferred)
2. Recency (latest valid_from)
3. Specificity (exact > range)
4. Consensus (weighted vote)
5. Validation (plausibility checks)

### Step 5: Frontend Implementation
1. Create React app with TypeScript
2. Build components:
   - TransactionTable (with bitemporal queries)
   - EntityGraph (merchant relationships)
   - ProvenanceViewer (drill down to sources)
   - ReconciliationDashboard
3. Implement views:
   - Monthly spending
   - Merchant analysis
   - Duplicate detection
   - Reconciliation conflicts

### Step 6: Testing & Validation
1. Load sample bank statements
2. Test clustering (finding duplicates)
3. Test reconciliation (conflict resolution)
4. Verify bitemporal queries work
5. Test provenance chain

## 🎯 FINANCE-SPECIFIC CONFIGURATIONS

### Transaction Fact-Type (finance/transaction.yaml)
```yaml
fact_type_id: finance_transaction
metadata:
  name: "Financial Transaction"
  pattern: atomic  # It's an Event
  domain: finance

ontology:
  node_kind: event
  subtype: transaction

schema:
  attribute_fields:
    date:
      type: date
      required: true
    amount:
      type: decimal
      required: true
      unit: USD
    description:
      type: string
      required: true
    category:
      type: string
      vocabulary: finance_categories
    account:
      type: string
      required: true
    balance_after:
      type: decimal
      unit: USD
  
  relationship_fields:
    paid_to:
      target_type: entity
      subtype: merchant
      required: false
    paid_for:
      target_type: event
      subtype: [medical_visit, legal_consultation, purchase]
      required: false

extraction:
  triggers:
    - document_type: bank_statement_pdf
      parser: bank_pdf_parser
    - document_type: transaction_csv
      parser: csv_parser

clustering:
  identity_signals:
    - field: date
      tolerance: 2_days
      weight: 0.3
      required: true
    - field: amount
      tolerance: 0.01
      weight: 0.4
      required: true
    - field: description
      method: fuzzy_match
      threshold: 0.8
      weight: 0.3
  
  combined_threshold: 0.85
  
  constraints:
    - rule: "no_two_transactions_same_second"
      action: "split_cluster"

reconciliation:
  field_strategies:
    amount:
      priority: [bank_statement, tiller, manual_entry]
    category:
      priority: [manual_override, tiller, ai_categorization]
    merchant:
      priority: [bank_statement, plaid, manual]
      transform: normalize_merchant_name
  
  default_strategy: most_recent
  tie_breaker: [source_priority, observed_at, value_hash]

validation:
  constraints:
    amount: {min: -1000000, max: 1000000}
    date: {min: "2020-01-01", max: "2030-12-31"}
  cross_field:
    - if: {amount: {lt: 0}} then: {category: {in: [debit, withdrawal, fee]}}
    - if: {amount: {gt: 0}} then: {category: {in: [credit, deposit, refund]}}

hypothesis:
  allow_forward_reference: true
  allowed_predicates: [paid_to, paid_for]
  min_confidence: 0.75
  ttl: 90_days

lifecycle:
  on_create:
    - trigger: merchant_extraction
    - trigger: category_prediction
    - notify: spending_tracker
  on_update:
    - invalidate_cache: [monthly_spending, merchant_summary]
```

## 📊 KEY QUERIES TO IMPLEMENT

### 1. Current Balance
```sql
SELECT 
    s.object->>'balance_after' as balance,
    s.valid_from as as_of
FROM statements s
JOIN nodes n ON s.subject_id = n.id
WHERE n.subtype = 'transaction'
    AND s.predicate = 'balance_after'
    AND s.valid_to IS NULL
ORDER BY s.valid_from DESC
LIMIT 1;
```

### 2. Monthly Spending by Category
```sql
SELECT 
    date_trunc('month', s.valid_from) as month,
    cat.object->>'value' as category,
    SUM((amt.object->>'value')::decimal) as total
FROM nodes n
JOIN statements amt ON n.id = amt.subject_id AND amt.predicate = 'amount'
JOIN statements cat ON n.id = cat.subject_id AND cat.predicate = 'category'
WHERE n.node_type = 'event' 
    AND n.subtype = 'transaction'
    AND amt.object->>'value'::decimal < 0
    AND amt.valid_to IS NULL
    AND cat.valid_to IS NULL
GROUP BY month, category
ORDER BY month DESC, total;
```

### 3. Bitemporal Query (What did we believe on date X?)
```sql
-- "What did we think our August spending was on September 15th?"
SELECT 
    SUM((s.object->>'value')::decimal) as believed_total
FROM statements s
JOIN nodes n ON s.subject_id = n.id
WHERE n.subtype = 'transaction'
    AND s.predicate = 'amount'
    AND s.observed_at <= '2024-09-15'::timestamptz
    AND s.valid_from >= '2024-08-01'::timestamptz
    AND s.valid_from < '2024-09-01'::timestamptz
    AND NOT EXISTS (
        SELECT 1 FROM statements s2 
        WHERE s2.subject_id = s.subject_id 
        AND s2.predicate = s.predicate
        AND s2.observed_at <= '2024-09-15'::timestamptz
        AND s2.observed_at > s.observed_at
    );
```

### 4. Provenance Chain
```sql
WITH RECURSIVE provenance AS (
    -- Start with a statement
    SELECT 
        s.id,
        s.object->>'value' as value,
        s.provenance,
        rd.observation_ids,
        1 as level
    FROM statements s
    LEFT JOIN reconciliation_decisions rd ON s.reconciliation_decision_id = rd.id
    WHERE s.id = :statement_id
    
    UNION ALL
    
    -- Get observations
    SELECT 
        o.id,
        o.payload::text as value,
        NULL as provenance,
        ARRAY[o.id] as observation_ids,
        p.level + 1
    FROM provenance p
    CROSS JOIN LATERAL unnest(p.observation_ids) as obs_id
    JOIN observations o ON o.id = obs_id::uuid
    WHERE p.level = 1
)
SELECT * FROM provenance ORDER BY level;
```

## 🔧 CRITICAL IMPLEMENTATION RULES

### 1. ALWAYS Bitemporal
- Every Statement MUST have valid_from, valid_to, observed_at
- Never UPDATE statements, always INSERT new versions
- Keep complete history

### 2. Immutable Observations
- Observations are NEVER modified after creation
- If a source corrects data, create NEW observation
- Link both to the reconciliation

### 3. Deterministic Reconciliation
- Apply hierarchy in EXACT order
- Use deterministic tie-breakers
- Log every decision in reconciliation_decisions

### 4. Configuration Over Code
- Domain logic in YAML, not Python
- New domains = new YAML, not new code
- Parser mappings in configuration

### 5. Provenance Everything
- Every Statement traces to Observations
- Every Observation traces to DocumentArtifact
- Every ReconciliationDecision logs why

### 6. Handle Uncertainty
- Use confidence scores everywhere
- Support forward references with TTL
- Keep N-best hypotheses when ambiguous

## 🚦 TESTING SCENARIOS

### Scenario 1: Duplicate Detection
- Upload same transaction from 2 sources (PDF + CSV)
- System should cluster them together
- Reconcile to single canonical transaction

### Scenario 2: Correction Handling
- Upload bank statement with amount $50.00
- Later upload correction showing $50.15
- Bitemporal: Can query both "what was true" and "what we believed"

### Scenario 3: Forward Reference
- Transaction mentions "Dr. Smith" but doctor entity doesn't exist
- Create stub entity with TTL
- When doctor info arrives, promote stub to verified

### Scenario 4: Multi-Source Reconciliation
- Bank says merchant is "AMZN*123"
- Credit card says "Amazon.com"
- Manual tag says "Amazon - Books"
- Reconcile to canonical "Amazon" with aliases

## 📈 SUCCESS METRICS

1. **Data Completeness**: 95%+ transactions have merchants identified
2. **Clustering Accuracy**: <1% false positive rate on duplicates
3. **Query Performance**: <100ms for current value, <500ms for aggregates
4. **Storage Efficiency**: 10x compression with TimescaleDB
5. **Audit Coverage**: 100% statements have provenance

## 🎨 UI/UX PRIORITIES

### Dashboard View
- Monthly spending trends (line chart)
- Category breakdown (pie chart)
- Recent transactions (data table)
- Reconciliation alerts (pending conflicts)

### Transaction View
- Full transaction list with filters
- Bitemporal timeline (show corrections)
- Provenance drill-down
- Manual override capability

### Merchant View
- Entity relationships graph
- Transaction history per merchant
- Alias management
- Category assignment

## 🔐 SECURITY CONSIDERATIONS

1. **API Authentication**: JWT tokens with refresh
2. **Data Encryption**: Encrypt sensitive fields in database
3. **File Storage**: Encrypt artifacts in MinIO
4. **Audit Logging**: Log all data modifications
5. **Access Control**: Role-based permissions

## 📝 CONFIGURATION FILES NEEDED

### 1. docker-compose.yml
```yaml
version: '3.8'

services:
  timescaledb:
    image: timescale/timescaledb-ha:pg14-latest
    environment:
      POSTGRES_DB: lifeos
      POSTGRES_USER: lifeos
      POSTGRES_PASSWORD: lifeos_secure_pass
    ports:
      - "5432:5432"
    volumes:
      - timescale_data:/home/postgres/pgdata

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  minio:
    image: minio/minio:latest
    ports:
      - "9000:9000"
      - "9001:9001"
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
    command: server /data --console-address ":9001"
    volumes:
      - minio_data:/data

volumes:
  timescale_data:
  minio_data:
```

### 2. Backend .env
```env
DATABASE_URL=postgresql+asyncpg://lifeos:lifeos_secure_pass@localhost/lifeos
REDIS_URL=redis://localhost:6379
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
SECRET_KEY=your-secret-key-here
ENVIRONMENT=development
```

### 3. Frontend .env
```env
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

## 🎯 DAY 1 DELIVERABLES

1. ✅ Complete database schema with bitemporal support
2. ✅ FastAPI backend with all CRUD endpoints
3. ✅ Finance domain parser (PDF + CSV)
4. ✅ Working 4-phase pipeline
5. ✅ Basic React dashboard

## 🚀 DAY 2 DELIVERABLES

1. ✅ Complete clustering with duplicate detection
2. ✅ Full reconciliation with all strategies
3. ✅ Bitemporal queries working
4. ✅ Provenance viewer UI
5. ✅ Production-ready with tests

## 💡 TIPS FOR CLAUDE CODE

1. **Start with the schema**: Get the database right first
2. **Test with real data early**: Use actual bank PDFs/CSVs
3. **Build incrementally**: Pipeline phase by phase
4. **Keep models consistent**: Pydantic ↔ SQLAlchemy ↔ TypeScript
5. **Log everything**: Helps debug the pipeline
6. **Use transactions**: Ensure data consistency
7. **Cache aggressively**: Statements are immutable once created

## 🆘 COMMON ISSUES & SOLUTIONS

### Issue: Clustering too aggressive (false positives)
Solution: Increase combined_threshold or adjust weights

### Issue: Reconciliation choosing wrong value  
Solution: Check priority order in YAML config

### Issue: Slow bitemporal queries
Solution: Add composite index on (subject_id, predicate, valid_from, observed_at)

### Issue: Forward references not resolving
Solution: Check TTL hasn't expired, verify promotion criteria

## 📚 REFERENCE DOCUMENTS

Remember you have access to:
1. `life-os-v2-specification.md` - Complete system spec
2. `life-os-quick-reference.md` - Quick lookup guide  
3. `life-os-v2-whats-new.md` - What changed from v1

Refer to these for:
- Detailed reconciliation strategies
- Complete example flows
- Edge cases handling
- Ontology definitions

---

# START HERE

1. First, set up the Docker environment
2. Create the database schema
3. Build the FastAPI backend structure
4. Implement finance domain parser
5. Build the pipeline
6. Create the React frontend
7. Test with real bank data

Remember: We're building the COMPLETE system, not an MVP. Every feature from the v2.0 spec should be implemented.

Good luck! You've got this! 🚀
