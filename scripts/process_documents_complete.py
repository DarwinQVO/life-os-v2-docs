"""
COMPLETE Batch Document Processor
Uses the complete orchestrator with ALL edge case handling
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime

# Add backend to path (script is now in /scripts, backend is ../backend)
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.pipeline.orchestrator_complete import CompleteOrchestrator
from app.core.database import AsyncSessionLocal


async def process_all_documents():
    """Process all documents with complete edge case handling"""

    print("\n" + "="*70)
    print("🚀 LIFE OS v2.0 - COMPLETE BATCH PROCESSOR")
    print("   (with ALL edge case handling)")
    print("="*70)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70 + "\n")

    db = AsyncSessionLocal()
    orchestrator = CompleteOrchestrator(
        db=db,
        fact_types_dir="fact-types",
        upload_dir="data/uploads"
    )

    base_dir = Path(__file__).parent.parent / "data" / "real-documents"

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

        # Get both CSV and PDF files
        csv_files = list(folder.glob("*.csv"))
        pdf_files = list(folder.glob("*.pdf"))
        all_files = csv_files + pdf_files

        if not all_files:
            print(f"📁 {folder_name}: No files found")
            continue

        print(f"\n📂 Processing {folder_name} ({len(all_files)} files: {len(csv_files)} CSVs, {len(pdf_files)} PDFs)")
        print("-" * 70)

        for file_path in all_files:
            try:
                result = await orchestrator.upload_and_process(
                    file_path=str(file_path),
                    filename=file_path.name,
                    source_type=source_type,
                    fact_type_id="finance_transaction"
                )

                results.append({
                    "file": file_path.name,
                    "source": source_type,
                    "result": result.to_dict()
                })

                if result.success:
                    print(f"  ✅ {file_path.name}")
                    print(f"     Schema: {result.schema_detected} ({result.schema_confidence:.2f})")
                    print(f"     Observations: {result.observations_valid + result.observations_partial}")
                    print(f"     Entities: {result.entities_verified} verified, {result.entities_unverified} unverified")
                    if result.stub_entities_created > 0:
                        print(f"     ⚠️  Stub entities: {result.stub_entities_created} (need review)")
                    if result.duplicates_skipped > 0:
                        print(f"     ⚠️  Duplicates skipped: {result.duplicates_skipped}")
                else:
                    print(f"  ⚠️  {file_path.name}")
                    print(f"     Error: {result.error}")
                    errors.append({
                        "file": file_path.name,
                        "error": result.error
                    })

            except Exception as e:
                print(f"  ❌ {file_path.name}")
                print(f"     Exception: {e}")
                errors.append({
                    "file": file_path.name,
                    "error": str(e)
                })

    await db.close()

    # Final Summary
    print("\n" + "="*70)
    print("📊 COMPLETE BATCH PROCESSING SUMMARY")
    print("="*70)

    if not results:
        print("❌ No files were processed")
        print("\nℹ️  Make sure you have CSV files in:")
        print("   /Users/darwinborges/Personal OS v2/data/real-documents/")
        return results

    total_files = len(results)
    successful = sum(1 for r in results if r["result"]["success"])
    failed = len(errors)

    # Aggregate metrics
    total_rows = sum(r["result"]["rows_parsed"] for r in results if r["result"]["success"])
    total_dups_skipped = sum(r["result"]["duplicates_skipped"] for r in results if r["result"]["success"])
    total_obs_valid = sum(r["result"]["observations_valid"] for r in results if r["result"]["success"])
    total_obs_partial = sum(r["result"]["observations_partial"] for r in results if r["result"]["success"])
    total_obs_invalid = sum(r["result"]["observations_invalid"] for r in results if r["result"]["success"])
    total_entities_verified = sum(r["result"]["entities_verified"] for r in results if r["result"]["success"])
    total_entities_unverified = sum(r["result"]["entities_unverified"] for r in results if r["result"]["success"])
    total_stub_entities = sum(r["result"]["stub_entities_created"] for r in results if r["result"]["success"])
    total_clusters = sum(r["result"]["clusters_found"] for r in results if r["result"]["success"])
    total_series = sum(r["result"]["series_detected"] for r in results if r["result"]["success"])
    total_relationships = sum(r["result"]["relationships_found"] for r in results if r["result"]["success"])

    print(f"Files processed: {total_files}")
    print(f"  ✅ Successful: {successful}")
    print(f"  ❌ Failed: {failed}")
    print()
    print(f"Rows parsed: {total_rows}")
    print(f"  ⚠️  Duplicates skipped: {total_dups_skipped}")
    print()
    print(f"Observations created: {total_obs_valid + total_obs_partial}")
    print(f"  ✅ Valid: {total_obs_valid}")
    print(f"  ⚠️  Partial: {total_obs_partial}")
    print(f"  ❌ Invalid: {total_obs_invalid}")
    print()
    print(f"Entities matched: {total_entities_verified + total_entities_unverified}")
    print(f"  ✅ Verified: {total_entities_verified}")
    print(f"  ⚠️  Unverified (stubs): {total_entities_unverified}")
    print(f"  📝 Review queue: {total_stub_entities} items")
    print()
    print(f"Clustering:")
    print(f"  🔍 Duplicate clusters: {total_clusters}")
    print(f"  🔄 Series detected: {total_series}")
    print(f"  🔗 Relationships: {total_relationships}")

    if errors:
        print("\n⚠️  ERRORS:")
        for error in errors:
            print(f"  - {error['file']}: {error['error']}")

    print("="*70)
    print(f"Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70 + "\n")

    # Show review queue items
    if total_stub_entities > 0:
        print("\n📝 REVIEW QUEUE - Unknown Merchants:")
        print("-" * 70)
        from app.pipeline.identity.stub_entity_manager import get_review_queue
        queue = get_review_queue()
        for i, item in enumerate(queue[:10], 1):  # Show first 10
            print(f"  {i}. {item['merchant_cleaned']}")
            print(f"     Raw: {item['merchant_raw']}")
        if len(queue) > 10:
            print(f"  ... and {len(queue) - 10} more")
        print("-" * 70)

    return results


async def process_single_file(file_path: str, source_type: str = "manual_upload"):
    """Process a single file with complete handling"""

    db = AsyncSessionLocal()
    orchestrator = CompleteOrchestrator(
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

    print("\n" + "="*70)
    print("RESULT:")
    print("="*70)
    import json
    print(json.dumps(result.to_dict(), indent=2))
    print("="*70 + "\n")

    # Show review queue if any
    if result.stub_entities_created > 0:
        from app.pipeline.identity.stub_entity_manager import get_review_queue
        queue = get_review_queue()
        print("\n📝 REVIEW QUEUE:")
        for item in queue:
            print(f"  - {item['merchant_cleaned']} (raw: {item['merchant_raw']})")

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
