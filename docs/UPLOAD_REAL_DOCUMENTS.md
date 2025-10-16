# 📂 Cómo Cargar Tus Documentos Reales

## Ubicación de Archivos

### Coloca tus documentos aquí:
```
/Users/darwinborges/Personal OS v2/data/real-documents/
```

### Estructura sugerida:
```
data/real-documents/
├── apple-card/
│   ├── apple-card-2024-01.csv
│   ├── apple-card-2024-02.csv
│   └── ...
├── chase-bank/
│   ├── chase-statement-jan-2024.pdf
│   ├── chase-statement-feb-2024.pdf
│   └── ...
├── amex/
│   ├── amex-2024-01.csv
│   └── ...
└── manual/
    └── miscellaneous-transactions.csv
```

## Formatos Soportados

### ✅ CSV (Funciona HOY)
- Columnas esperadas: `date`, `description`, `amount`, `account`, `category` (opcional)
- Ejemplo:
```csv
date,description,amount,account,category
2024-01-15,Netflix Subscription,-15.99,Apple Card,Entertainment
2024-01-16,Whole Foods,-87.43,Chase Checking,Groceries
```

### 🚧 PDF (Próximamente)
- Statements bancarios
- Formatos: Chase, Bank of America, Wells Fargo, etc.

## Cómo Procesar

### Opción 1: API Endpoint (Recomendado)
```bash
# Procesar un archivo
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -F "file=@/Users/darwinborges/Personal OS v2/data/real-documents/apple-card/apple-card-2024-01.csv" \
  -F "source_type=apple_card"
```

### Opción 2: Script Python
```python
from app.pipeline.orchestrator_simplified import SimplifiedOrchestrator
from app.core.database import get_db

async def process_my_documents():
    db = await get_db()
    orchestrator = SimplifiedOrchestrator(db)

    # Procesar Apple Card
    result = await orchestrator.upload_and_process(
        file_path="/Users/darwinborges/Personal OS v2/data/real-documents/apple-card/apple-card-2024-01.csv",
        filename="apple-card-2024-01.csv",
        source_type="apple_card",
        fact_type_id="finance_transaction"
    )

    print(result.to_dict())
```

### Opción 3: Batch Script (Procesar todos)
Crea este archivo: `process_all_real_documents.py`

```python
import asyncio
from pathlib import Path
from app.pipeline.orchestrator_simplified import SimplifiedOrchestrator
from app.core.database import SessionLocal

async def process_all_documents():
    """Process all documents in real-documents folder"""

    db = SessionLocal()
    orchestrator = SimplifiedOrchestrator(db)

    base_dir = Path("/Users/darwinborges/Personal OS v2/data/real-documents")

    # Map folders to source types
    source_mapping = {
        "apple-card": "apple_card",
        "chase-bank": "chase_bank",
        "amex": "amex",
        "manual": "manual_upload"
    }

    results = []

    for folder_name, source_type in source_mapping.items():
        folder = base_dir / folder_name
        if not folder.exists():
            print(f"⚠️  Folder not found: {folder}")
            continue

        # Process all CSV files in folder
        for csv_file in folder.glob("*.csv"):
            print(f"\n{'='*60}")
            print(f"Processing: {csv_file.name}")
            print(f"Source: {source_type}")
            print('='*60)

            result = await orchestrator.upload_and_process(
                file_path=str(csv_file),
                filename=csv_file.name,
                source_type=source_type,
                fact_type_id="finance_transaction"
            )

            results.append({
                "file": csv_file.name,
                "source": source_type,
                "result": result.to_dict()
            })

    # Summary
    print("\n" + "="*60)
    print("📊 BATCH PROCESSING SUMMARY")
    print("="*60)

    total_obs = sum(r["result"]["observations_created"] for r in results)
    total_entities = sum(r["result"]["entities_matched"] for r in results)
    total_clusters = sum(r["result"]["clusters_found"] for r in results)
    total_series = sum(r["result"]["series_detected"] for r in results)

    print(f"Files processed: {len(results)}")
    print(f"Total observations: {total_obs}")
    print(f"Entities matched: {total_entities}")
    print(f"Clusters found: {total_clusters}")
    print(f"Series detected: {total_series}")
    print("="*60 + "\n")

    await db.close()

    return results

if __name__ == "__main__":
    asyncio.run(process_all_documents())
```

## Qué Va a Pasar

Cuando proceses tus documentos, el sistema hará:

### 1. Upload & Deduplication ✅
- Calcula SHA-256 hash
- Chequea si ya fue procesado
- Guarda en `data/uploads/`

### 2. Parse & Normalize ✅
- Lee CSV (o PDF cuando esté listo)
- Normaliza timestamps a UTC
- Limpia merchant names
- Normaliza currency

### 3. Create Observations ✅
- Crea registros inmutables en DB
- Cada transacción = 1 observation
- Incluye provenance completa

### 4. Entity Resolution ✅

#### 4a. Entity Matcher
- Busca en registry de 100+ merchants
- Fuzzy match (threshold 0.8)
- Enriquece con `merchant_id`
- Crea stub si no existe

#### 4b. Transaction Clusterer (SOLO Apple Card)
- Usa 4 identity signals:
  - Date ±2 days (weight 0.3)
  - Amount ±$0.01 (weight 0.4)
  - Description fuzzy 80% (weight 0.3)
  - Account exact match (bonus)
- Combined threshold: 0.85
- Encuentra duplicados

#### 4c. Series Matcher
- Agrupa por merchant
- Detecta patrones recurrentes
- Identifica: Netflix, Spotify, Rent, etc.

#### 4d. Relationship Matcher
- Encuentra refunds → original
- Detecta split payments
- Identifica transfers

## Resultado Esperado

```json
{
  "success": true,
  "observations_created": 247,
  "entities_matched": 198,
  "clusters_found": 12,
  "series_detected": 8,
  "relationships_found": 3,
  "metadata": {
    "artifact_id": "550e8400-e29b-41d4-a716-446655440000",
    "filename": "apple-card-2024-01.csv",
    "source_type": "apple_card",
    "entity_links": [...],
    "clusters": [...],
    "series_links": [...],
    "relationships": [...]
  }
}
```

## Próximos Pasos

Una vez que Entity Resolution funcione al 100%:

1. ✅ Verificar clusters (son correctos los duplicados?)
2. ✅ Verificar series (Netflix, Spotify detectados?)
3. ✅ Verificar relationships (refunds linkados?)
4. 🚧 Implementar Phase 3: Reconciliation
5. 🚧 Implementar Phase 4: Canonical Creation

## Dónde Están Los Datos

### Database (TimescaleDB)
```sql
-- Ver observations
SELECT * FROM observations ORDER BY observed_at DESC LIMIT 10;

-- Ver entity links (en metadata)
SELECT
    id,
    payload->>'description' as description,
    payload->>'merchant_id' as merchant_id,
    payload->>'merchant_name' as merchant_name
FROM observations
WHERE payload->>'merchant_id' IS NOT NULL;

-- Ver clusters
SELECT * FROM cluster_sets;
```

### File System
```
data/
├── uploads/           # Documentos procesados
│   └── <uuid>_<filename>
└── real-documents/    # TUS DOCUMENTOS AQUÍ
    ├── apple-card/
    ├── chase-bank/
    └── ...
```

## Troubleshooting

### "No observations extracted"
- Revisa formato CSV
- Debe tener columnas: date, description, amount, account
- Usa comas como delimitador

### "Unknown fact-type"
- Verifica que `fact-types/finance/transaction.yaml` exista
- Chequea que `fact_type_id: finance_transaction`

### "Database connection error"
- Asegúrate que TimescaleDB esté corriendo
- `docker-compose up timescaledb`

---

# 🚀 EMPIEZA AQUÍ

1. **Crea la carpeta**: `mkdir -p "data/real-documents/apple-card"`
2. **Copia tus CSVs**: Mueve tus archivos Apple Card ahí
3. **Corre el script**: `python process_all_real_documents.py`
4. **Verifica resultados**: Chequea la salida en consola

¿Listo para datos REALES? 💪
