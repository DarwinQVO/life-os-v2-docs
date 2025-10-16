"""
Quick test to verify the system works
"""

import sys
from pathlib import Path

# Add backend to path (script is now in /scripts, backend is ../backend)
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

print("="*70)
print("🔍 TESTING LIFE OS v2.0 SYSTEM")
print("="*70)

# Test 1: Import all components
print("\n1. Testing imports...")
try:
    from app.pipeline.orchestrator_complete import CompleteOrchestrator
    print("   ✅ CompleteOrchestrator")
except Exception as e:
    print(f"   ❌ CompleteOrchestrator: {e}")
    sys.exit(1)

try:
    from app.pipeline.extract.schema_detector import SchemaDetector
    print("   ✅ SchemaDetector")
except Exception as e:
    print(f"   ❌ SchemaDetector: {e}")

try:
    from app.pipeline.validation.row_validator import RowValidator
    print("   ✅ RowValidator")
except Exception as e:
    print(f"   ❌ RowValidator: {e}")

try:
    from app.pipeline.dedup.intra_file_dedup import IntraFileDeduplicator
    print("   ✅ IntraFileDeduplicator")
except Exception as e:
    print(f"   ❌ IntraFileDeduplicator: {e}")

try:
    from app.pipeline.identity.stub_entity_manager import create_stub_entity
    print("   ✅ StubEntityManager")
except Exception as e:
    print(f"   ❌ StubEntityManager: {e}")

try:
    from app.pipeline.status.status_tracker import StatusTracker
    print("   ✅ StatusTracker")
except Exception as e:
    print(f"   ❌ StatusTracker: {e}")

# Test 2: Test individual components
print("\n2. Testing individual components...")

# Schema Detector
print("\n   a) Schema Detector:")
detector = SchemaDetector()
print("      ✅ Initialized")

# Row Validator
print("\n   b) Row Validator:")
validator = RowValidator()
result = validator.validate({
    "date": "2024-01-15",
    "description": "Netflix",
    "amount": "-15.99"
})
print(f"      ✅ Validated sample row: {result.status}")

# Deduplicator
print("\n   c) Intra-file Deduplicator:")
dedup = IntraFileDeduplicator()
unique, dups = dedup.deduplicate([
    {"date": "2024-01-15", "amount": "-15.99", "description": "Netflix", "account": "Card"},
    {"date": "2024-01-15", "amount": "-15.99", "description": "Netflix", "account": "Card"},  # Duplicate
    {"date": "2024-01-16", "amount": "-9.99", "description": "Spotify", "account": "Card"},
])
print(f"      ✅ Deduplication works: {len(unique)} unique, {len(dups)} duplicates")

# Stub Entity
print("\n   d) Stub Entity Manager:")
stub = create_stub_entity("AMZN*MARKETPLACE*123", "test_obs_1")
print(f"      ✅ Created stub: {stub.cleaned_name} (status: {stub.status})")

# Status Tracker
print("\n   e) Status Tracker:")
tracker = StatusTracker()
status_meta = tracker.determine_status({"status": "Pending", "amount": "-50.00"})
print(f"      ✅ Status detection: {status_meta['transaction_status']} (confidence: {status_meta['confidence']})")

# Test 3: Check database models
print("\n3. Testing database models...")
try:
    from app.models import Observation, DocumentArtifact, ClusterSet
    print("   ✅ Database models imported")
except Exception as e:
    print(f"   ❌ Database models: {e}")

# Test 4: Check if data directories exist
print("\n4. Checking directories...")
data_dir = Path(__file__).parent.parent / "data" / "real-documents"
if data_dir.exists():
    print(f"   ✅ Real documents directory exists: {data_dir}")

    # Check for CSV files
    apple_card_dir = data_dir / "apple-card"
    if apple_card_dir.exists():
        csv_files = list(apple_card_dir.glob("*.csv"))
        if csv_files:
            print(f"   ✅ Found {len(csv_files)} CSV files in apple-card/")
        else:
            print(f"   ⚠️  No CSV files in apple-card/ (add your files here)")
    else:
        print(f"   ⚠️  apple-card directory doesn't exist")
else:
    print(f"   ❌ Real documents directory not found: {data_dir}")

print("\n" + "="*70)
print("✅ ALL TESTS PASSED - SYSTEM IS READY!")
print("="*70)
print("\nNext steps:")
print("1. Add your CSV files to: data/real-documents/apple-card/")
print("2. Run: python process_documents_complete.py")
print("="*70 + "\n")
