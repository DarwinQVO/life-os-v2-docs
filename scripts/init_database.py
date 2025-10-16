"""
Initialize Database
Creates all tables needed for Life OS v2.0
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path (script is now in /scripts, backend is ../backend)
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.core.database import init_db, engine, Base

# Import all models to register them with Base
from app.models.nodes import Node
from app.models.statements import Statement
from app.models.observations import Observation, DocumentArtifact
from app.models.clusters import ClusterSet
from app.models.reconciliation import ReconciliationDecision


async def initialize_database():
    """Create all database tables"""

    print("="*70)
    print("🗄️  INITIALIZING DATABASE")
    print("="*70)

    try:
        # Create all tables
        async with engine.begin() as conn:
            print("\n📋 Creating tables...")
            await conn.run_sync(Base.metadata.create_all)

        print("\n✅ Database initialized successfully!")
        print("\nTables created:")
        print("  - nodes")
        print("  - statements")
        print("  - observations")
        print("  - document_artifacts")
        print("  - cluster_sets")
        print("  - reconciliation_decisions")

        print("\n" + "="*70)
        print("✅ READY TO PROCESS DOCUMENTS")
        print("="*70)
        print("\nNext step:")
        print("  python3 scripts/process_documents_complete.py")
        print("="*70 + "\n")

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(initialize_database())
