"""
Batch processor for real documents
Processes all CSVs in data/real-documents/
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.pipeline.orchestrator_simplified import SimplifiedOrchestrator
from app.core.database import SessionLocal


async def process_all_documents():
    """Process all documents in real-documents folder"""

    print("\n" + "="*60)
    print("🚀 LIFE OS v2.0 - BATCH DOCUMENT PROCESSOR")
    print("="*60)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60 + "\n")

    db = SessionLocal()
    orchestrator = SimplifiedOrchestrator(
        db=db,
        fact_types_dir="fact-types",
        upload_dir="data/uploads"
    )

    base_dir = Path(__file__).parent.parent / "data" / "real-documents"

    # Map folders to source types
    source_mapping = {
        "apple-card": "apple_card",
        "chase-bank": "chase_bank",
        "amex": "amex",
        "manual": "manual_upload"
    }

    results = []
    errors = []

    for folder_name, source_type in source_mapping.items():
        folder = base_dir / folder_name
        if not folder.exists():
            print(f"⚠️  Folder not found: {folder}")
            continue

        # Get all CSV files
        csv_files = list(folder.glob("*.csv"))
        if not csv_files:
            print(f"📁 {folder_name}: No CSV files found")
            continue

        print(f"\n📂 Processing {folder_name} ({len(csv_files)} files)")
        print("-" * 60)

        # Process each CSV
        for csv_file in csv_files:
            try:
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

                # Quick summary
                if result.success:
                    print(f"  ✅ {csv_file.name}")
                    print(f"     Observations: {result.observations_created}")
                    print(f"     Entities: {result.entities_matched}")
                    print(f"     Clusters: {result.clusters_found}")
                    print(f"     Series: {result.series_detected}")
                else:
                    print(f"  ⚠️  {csv_file.name}")
                    print(f"     Error: {result.error}")
                    errors.append({
                        "file": csv_file.name,
                        "error": result.error
                    })

            except Exception as e:
                print(f"  ❌ {csv_file.name}")
                print(f"     Exception: {e}")
                errors.append({
                    "file": csv_file.name,
                    "error": str(e)
                })

    await db.close()

    # Final Summary
    print("\n" + "="*60)
    print("📊 BATCH PROCESSING SUMMARY")
    print("="*60)

    if not results:
        print("❌ No files were processed")
        print("\nℹ️  Make sure you have CSV files in:")
        print("   /Users/darwinborges/Personal OS v2/data/real-documents/")
        print("\nFolder structure:")
        print("   data/real-documents/")
        print("   ├── apple-card/*.csv")
        print("   ├── chase-bank/*.csv")
        print("   ├── amex/*.csv")
        print("   └── manual/*.csv")
        return results

    total_files = len(results)
    successful = sum(1 for r in results if r["result"]["success"])
    failed = len(errors)

    total_obs = sum(r["result"]["observations_created"] for r in results if r["result"]["success"])
    total_entities = sum(r["result"]["entities_matched"] for r in results if r["result"]["success"])
    total_clusters = sum(r["result"]["clusters_found"] for r in results if r["result"]["success"])
    total_series = sum(r["result"]["series_detected"] for r in results if r["result"]["success"])
    total_relationships = sum(r["result"]["relationships_found"] for r in results if r["result"]["success"])

    print(f"Files processed: {total_files}")
    print(f"  ✅ Successful: {successful}")
    print(f"  ❌ Failed: {failed}")
    print()
    print(f"Total observations: {total_obs}")
    print(f"Entities matched: {total_entities}")
    print(f"Clusters found: {total_clusters}")
    print(f"Series detected: {total_series}")
    print(f"Relationships found: {total_relationships}")

    if errors:
        print("\n⚠️  ERRORS:")
        for error in errors:
            print(f"  - {error['file']}: {error['error']}")

    print("="*60)
    print(f"Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60 + "\n")

    return results


async def process_single_file(file_path: str, source_type: str = "manual_upload"):
    """Process a single file"""

    db = SessionLocal()
    orchestrator = SimplifiedOrchestrator(
        db=db,
        fact_types_dir="fact-types",
        upload_dir="data/uploads"
    )

    file_path_obj = Path(file_path)

    result = await orchestrator.upload_and_process(
        file_path=str(file_path_obj),
        filename=file_path_obj.name,
        source_type=source_type,
        fact_type_id="finance_transaction"
    )

    await db.close()

    print("\n" + "="*60)
    print("RESULT:")
    print("="*60)
    import json
    print(json.dumps(result.to_dict(), indent=2))
    print("="*60 + "\n")

    return result


if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Process single file
        file_path = sys.argv[1]
        source_type = sys.argv[2] if len(sys.argv) > 2 else "manual_upload"

        print(f"Processing single file: {file_path}")
        print(f"Source type: {source_type}\n")

        asyncio.run(process_single_file(file_path, source_type))
    else:
        # Process all files
        asyncio.run(process_all_documents())
