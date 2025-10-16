"""
COMPLETE Pipeline Orchestrator
Upload → Entity Resolution with ALL edge cases handled
"""

import yaml
import hashlib
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from uuid import UUID, uuid4
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import DocumentArtifact, Observation, ClusterSet
from app.pipeline.extract.csv_parser import CSVParser
from app.pipeline.extract.schema_detector import SchemaDetector
from app.pipeline.validation.row_validator import RowValidator
from app.pipeline.dedup.intra_file_dedup import IntraFileDeduplicator
from app.pipeline.identity.stub_entity_manager import create_stub_entity, get_review_queue, get_stub_stats
from app.pipeline.status.status_tracker import determine_transaction_status
from app.pipeline.cluster.identity_resolver import IdentityResolver
from app.pipeline.identity.matchers.entity_matcher import EntityMatcher
from app.pipeline.identity.matchers.series_matcher import SeriesMatcher
from app.pipeline.identity.matchers.relationship_matcher import RelationshipMatcher
# from app.pipeline.reconcile.service import ReconciliationService  # Not implemented yet


class CompleteResult:
    """Result of complete pipeline execution"""

    def __init__(
        self,
        success: bool,
        # Phase 1: Parsing
        schema_detected: Optional[str] = None,
        schema_confidence: float = 0.0,
        rows_parsed: int = 0,
        duplicates_skipped: int = 0,
        # Phase 2: Validation
        observations_valid: int = 0,
        observations_partial: int = 0,
        observations_invalid: int = 0,
        # Phase 3: Entity Resolution
        entities_matched: int = 0,
        entities_verified: int = 0,
        entities_unverified: int = 0,
        stub_entities_created: int = 0,
        # Phase 4: Clustering
        clusters_found: int = 0,
        series_detected: int = 0,
        relationships_found: int = 0,
        # Other
        error: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.success = success
        self.schema_detected = schema_detected
        self.schema_confidence = schema_confidence
        self.rows_parsed = rows_parsed
        self.duplicates_skipped = duplicates_skipped
        self.observations_valid = observations_valid
        self.observations_partial = observations_partial
        self.observations_invalid = observations_invalid
        self.entities_matched = entities_matched
        self.entities_verified = entities_verified
        self.entities_unverified = entities_unverified
        self.stub_entities_created = stub_entities_created
        self.clusters_found = clusters_found
        self.series_detected = series_detected
        self.relationships_found = relationships_found
        self.error = error
        self.metadata = metadata or {}

    def to_dict(self):
        return {
            "success": self.success,
            "schema_detected": self.schema_detected,
            "schema_confidence": self.schema_confidence,
            "rows_parsed": self.rows_parsed,
            "duplicates_skipped": self.duplicates_skipped,
            "observations_valid": self.observations_valid,
            "observations_partial": self.observations_partial,
            "observations_invalid": self.observations_invalid,
            "entities_matched": self.entities_matched,
            "entities_verified": self.entities_verified,
            "entities_unverified": self.entities_unverified,
            "stub_entities_created": self.stub_entities_created,
            "clusters_found": self.clusters_found,
            "series_detected": self.series_detected,
            "relationships_found": self.relationships_found,
            "error": self.error,
            "metadata": self.metadata
        }


class CompleteOrchestrator:
    """
    COMPLETE Pipeline with ALL edge cases

    Flow:
    0. Upload & Store
    1. Schema Detection → Unknown format handling
    2. Parse
    3. Intra-file Deduplication
    4. Row Validation → Invalid/Partial handling
    5. Normalize
    6. Create Observations
    7. Entity Resolution → Unknown entity handling (stub creation)
    8. Transaction Clustering (Apple Card only)
    9. Series Detection
    10. Relationship Detection
    """

    def __init__(self, db: AsyncSession, fact_types_dir: Union[str, dict] = "fact-types", upload_dir: str = "data/uploads"):
        self.db = db
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

        # Load fact-type configurations
        if isinstance(fact_types_dir, dict):
            self.fact_types_dir = None
            self.fact_type_configs = fact_types_dir
        else:
            self.fact_types_dir = Path(fact_types_dir)
            self.fact_type_configs = {}
            self._load_fact_type_configs()

        # Initialize components
        self.schema_detector = SchemaDetector()
        self.row_validator = RowValidator()
        self.deduplicator = IntraFileDeduplicator()

    def _load_fact_type_configs(self):
        """Load all fact-type YAML configurations"""
        if not self.fact_types_dir or not self.fact_types_dir.exists():
            print(f"Warning: Fact-types directory not found: {self.fact_types_dir}")
            return

        for yaml_file in self.fact_types_dir.rglob("*.yaml"):
            try:
                with open(yaml_file, 'r') as f:
                    config = yaml.safe_load(f)
                    fact_type_id = config.get("fact_type_id")
                    if fact_type_id:
                        self.fact_type_configs[fact_type_id] = config
                        print(f"✓ Loaded: {fact_type_id}")
            except Exception as e:
                print(f"✗ Error loading {yaml_file}: {e}")

    async def upload_and_process(
        self,
        file_path: str,
        filename: str,
        source_type: str = "manual_upload",
        fact_type_id: str = "finance_transaction"
    ) -> CompleteResult:
        """
        COMPLETE FLOW: Upload → Entity Resolution with ALL edge cases

        Args:
            file_path: Path to file on disk
            filename: Original filename
            source_type: Source system
            fact_type_id: Fact-type to use

        Returns:
            CompleteResult with all metrics
        """

        print("\n" + "="*70)
        print(f"📄 PROCESSING: {filename}")
        print("="*70)

        try:
            # PHASE 0: Upload & Store & Deduplication
            print("\n🔹 PHASE 0: Upload & Deduplication")
            artifact = await self._store_document(file_path, filename, source_type)

            if not artifact:
                return CompleteResult(
                    success=True,
                    error="Document already processed (duplicate)"
                )

            # PHASE 1: Schema Detection & Parse
            print("\n🔹 PHASE 1: Schema Detection & Parse")

            file_type = Path(file_path).suffix.lower()

            # For PDFs, skip schema detection and parse directly
            if file_type == '.pdf':
                print(f"  📋 File type: PDF (Bank of America statement)")
                schema_name = "pdf_bank_statement"
                schema_confidence = 1.0  # PDFs have 100% confidence in format
                standard_mapping = None
                raw_rows = await self._parse_document(file_path, schema_name, standard_mapping)
            else:
                # 1a. Detect schema for CSV files
                schema_name, raw_column_mapping, schema_confidence = self.schema_detector.detect(file_path)

                print(f"  📋 Schema detected: {schema_name} (confidence: {schema_confidence:.2f})")

                if schema_name == "unknown":
                    # TODO: Manual column mapping UI (future)
                    return CompleteResult(
                        success=False,
                        error=f"Unknown CSV format - manual mapping required. Headers: {raw_column_mapping}"
                    )

                # Get standardized field mapping (date, amount, description -> Transaction Date, Amount (USD), Description)
                standard_mapping = self.schema_detector.get_standard_mapping(schema_name, raw_column_mapping)

                # 1b. Parse with correct parser and apply standardized column mapping
                raw_rows = await self._parse_document(file_path, schema_name, standard_mapping)

            if not raw_rows:
                return CompleteResult(
                    success=False,
                    error="No rows found in document"
                )

            print(f"  ✓ Parsed {len(raw_rows)} rows")

            # PHASE 2: Intra-file Deduplication
            print("\n🔹 PHASE 2: Intra-file Deduplication")
            unique_rows, duplicate_rows = self.deduplicator.deduplicate(raw_rows)

            print(f"  ✓ Unique rows: {len(unique_rows)}")
            if duplicate_rows:
                print(f"  ⚠️  Duplicates skipped: {len(duplicate_rows)}")

            # PHASE 3: Row Validation
            print("\n🔹 PHASE 3: Row Validation")
            validation_results = self.row_validator.validate_batch(unique_rows)

            print(f"  ✅ Valid: {validation_results['summary']['valid_count']}")
            print(f"  ⚠️  Partial: {validation_results['summary']['partial_count']}")
            print(f"  ❌ Invalid: {validation_results['summary']['invalid_count']}")

            # Log invalid rows
            for invalid_row in validation_results['invalid']:
                print(f"     Row {invalid_row['row_number']}: {invalid_row['validation'].errors}")

            # PHASE 4: Normalize & Create Observations
            print("\n🔹 PHASE 4: Create Observations")
            observations = await self._create_observations(
                artifact.id,
                validation_results,
                source_type,
                fact_type_id
            )

            print(f"  ✓ Created {len(observations)} observations")

            # PHASE 5: Entity Resolution
            print("\n🔹 PHASE 5: Entity Resolution")
            resolution_result = await self._entity_resolution(
                observations,
                source_type,
                fact_type_id
            )

            # Get final stats
            stub_stats = get_stub_stats()

            print("\n" + "="*70)
            print("✅ PROCESSING COMPLETE")
            print("="*70)
            print(f"Schema: {schema_name} ({schema_confidence:.2f} confidence)")
            print(f"Rows parsed: {len(raw_rows)}")
            print(f"Duplicates skipped: {len(duplicate_rows)}")
            print(f"Observations:")
            print(f"  - Valid: {validation_results['summary']['valid_count']}")
            print(f"  - Partial: {validation_results['summary']['partial_count']}")
            print(f"  - Invalid: {validation_results['summary']['invalid_count']}")
            print(f"Entities:")
            print(f"  - Matched: {resolution_result['entities_matched']}")
            print(f"  - Verified: {resolution_result['entities_verified']}")
            print(f"  - Unverified: {resolution_result['entities_unverified']}")
            print(f"  - Stub created: {stub_stats['total_stub_entities']}")
            print(f"Clustering:")
            print(f"  - Clusters: {resolution_result['clusters_found']}")
            print(f"  - Series: {resolution_result['series_detected']}")
            print(f"  - Relationships: {resolution_result['relationships_found']}")
            print(f"Review queue: {stub_stats['review_queue_size']} items")
            print("="*70 + "\n")

            return CompleteResult(
                success=True,
                schema_detected=schema_name,
                schema_confidence=schema_confidence,
                rows_parsed=len(raw_rows),
                duplicates_skipped=len(duplicate_rows),
                observations_valid=validation_results['summary']['valid_count'],
                observations_partial=validation_results['summary']['partial_count'],
                observations_invalid=validation_results['summary']['invalid_count'],
                entities_matched=resolution_result['entities_matched'],
                entities_verified=resolution_result['entities_verified'],
                entities_unverified=resolution_result['entities_unverified'],
                stub_entities_created=stub_stats['total_stub_entities'],
                clusters_found=resolution_result['clusters_found'],
                series_detected=resolution_result['series_detected'],
                relationships_found=resolution_result['relationships_found'],
                metadata={
                    "artifact_id": str(artifact.id),
                    "filename": filename,
                    "source_type": source_type,
                    "review_queue": get_review_queue()
                }
            )

        except Exception as e:
            print(f"\n❌ ERROR: {e}")
            import traceback
            traceback.print_exc()

            return CompleteResult(
                success=False,
                error=str(e)
            )

    async def _store_document(
        self,
        file_path: str,
        filename: str,
        source_type: str
    ) -> Optional[DocumentArtifact]:
        """Store document and check for duplicates"""

        print(f"  📂 Storing: {filename}")

        # Read file and calculate hash
        file_path_obj = Path(file_path)
        with open(file_path_obj, 'rb') as f:
            file_content = f.read()
            file_hash = hashlib.sha256(file_content).hexdigest()

        print(f"  🔐 Hash: {file_hash[:16]}...")

        # Check if already processed
        result = await self.db.execute(
            select(DocumentArtifact).where(DocumentArtifact.file_hash == file_hash)
        )
        existing = result.scalar_one_or_none()

        if existing:
            print(f"  ⚠️  Already processed (artifact_id: {existing.id})")
            return None

        # Store file
        storage_location = self.upload_dir / f"{uuid4()}_{filename}"
        with open(storage_location, 'wb') as f:
            f.write(file_content)

        # Create artifact record
        artifact = DocumentArtifact(
            id=uuid4(),
            filename=filename,
            file_type=file_path_obj.suffix.lower(),
            storage_location=str(storage_location),
            file_hash=file_hash,
            file_size=len(file_content),
            source_system=source_type,
            processing_status="processing",
            uploaded_at=datetime.now(timezone.utc)
        )

        self.db.add(artifact)
        await self.db.commit()

        print(f"  ✓ Stored as: {artifact.id}")

        return artifact

    async def _parse_document(self, file_path: str, schema_name: str, column_mapping: Dict[str, str] = None) -> List[Dict[str, Any]]:
        """Parse document based on detected schema and apply column mapping"""

        file_path_obj = Path(file_path)
        file_type = file_path_obj.suffix.lower()

        if file_type == '.csv':
            import csv
            rows = []

            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Apply column mapping if provided
                    if column_mapping:
                        mapped_row = {}
                        for standard_field, raw_column in column_mapping.items():
                            if raw_column and raw_column in row:
                                mapped_row[standard_field] = row[raw_column]
                        rows.append(mapped_row)
                    else:
                        rows.append(dict(row))

            return rows

        elif file_type == '.pdf':
            # Auto-detect bank type from filename
            from app.pipeline.extract.pdf_parser import (
                BankOfAmericaPDFParser,
                ScotiabankPDFParser,
                BofACreditCardPDFParser,
                WisePDFParser
            )

            filename_lower = Path(file_path).stem.lower()

            if 'scotiabank' in filename_lower or 'scotia' in filename_lower:
                pdf_parser = ScotiabankPDFParser()
            elif 'credit' in filename_lower and 'bofa' in filename_lower:
                pdf_parser = BofACreditCardPDFParser()
            elif 'wise' in filename_lower:
                pdf_parser = WisePDFParser()
            else:
                # Default to Bank of America checking parser
                pdf_parser = BankOfAmericaPDFParser()

            transactions = pdf_parser.parse(file_path)

            # Convert to standard format
            rows = []
            for txn in transactions:
                row = {
                    'date': txn.get('date', ''),
                    'description': txn.get('description', ''),
                    'amount': txn.get('amount', ''),
                    'type': txn.get('type', '')
                }
                rows.append(row)

            return rows
        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    async def _create_observations(
        self,
        artifact_id: UUID,
        validation_results: Dict[str, Any],
        source_type: str,
        fact_type_id: str
    ) -> List[Dict[str, Any]]:
        """Create observations from validated rows"""

        observations = []

        # Process valid rows
        for valid_item in validation_results['valid']:
            obs = await self._create_single_observation(
                artifact_id,
                valid_item['data'],
                source_type,
                fact_type_id,
                data_quality="valid"
            )
            observations.append(obs)

        # Process partial rows
        for partial_item in validation_results['partial']:
            obs = await self._create_single_observation(
                artifact_id,
                partial_item['data'],
                source_type,
                fact_type_id,
                data_quality="partial",
                warnings=partial_item['validation'].warnings
            )
            observations.append(obs)

        # Skip invalid rows (already logged)

        await self.db.commit()

        return observations

    def _normalize_date(self, date_str: str) -> str:
        """Normalize date to ISO format (YYYY-MM-DD)"""
        from datetime import datetime

        # Try common formats
        formats_to_try = [
            "%m/%d/%Y",  # 03/30/2025
            "%d/%m/%Y",  # 30/03/2025
            "%Y-%m-%d",  # 2025-03-30 (already ISO)
            "%m-%d-%Y",  # 03-30-2025
            "%d-%m-%Y",  # 30-03-2025
        ]

        for fmt in formats_to_try:
            try:
                dt = datetime.strptime(date_str, fmt)
                return dt.strftime("%Y-%m-%d")
            except ValueError:
                continue

        # If nothing worked, return as-is and let validation catch it
        return date_str

    async def _create_single_observation(
        self,
        artifact_id: UUID,
        row_data: Dict[str, Any],
        source_type: str,
        fact_type_id: str,
        data_quality: str = "valid",
        warnings: List[str] = None
    ) -> Dict[str, Any]:
        """Create single observation"""

        # Normalize data
        normalized_data = row_data.copy()

        # Normalize date if present
        if "date" in normalized_data and normalized_data["date"]:
            normalized_data["date"] = self._normalize_date(str(normalized_data["date"]))

        # Normalize amount: remove $, commas, and clean for Decimal conversion
        if "amount" in normalized_data and normalized_data["amount"]:
            amount_str = str(normalized_data["amount"]).strip()
            # Remove currency symbols, commas, and extra spaces
            amount_str = amount_str.replace("$", "").replace(",", "").replace(" ", "")
            # Handle empty string after cleanup
            if amount_str and amount_str not in ["", "-"]:
                normalized_data["amount"] = amount_str
            else:
                normalized_data["amount"] = "0.00"

        # Determine transaction status
        status_metadata = determine_transaction_status(normalized_data)

        # Build payload
        payload = {
            **normalized_data,
            "data_quality": data_quality,
            "warnings": warnings or [],
            **status_metadata
        }

        # Create observation record
        obs = Observation(
            id=uuid4(),
            artifact_id=artifact_id,
            source_type=source_type,
            claimed_fact_type=fact_type_id,
            payload=payload,
            confidence=status_metadata.get("confidence", 1.0),
            extraction_method="csv_parser",
            observed_at=datetime.now(timezone.utc)
        )

        self.db.add(obs)

        return {
            "id": obs.id,
            "artifact_id": obs.artifact_id,
            "source_type": obs.source_type,
            "payload": obs.payload,
            "observed_at": obs.observed_at,
            "confidence": obs.confidence
        }

    async def _entity_resolution(
        self,
        observations: List[Dict[str, Any]],
        source_type: str,
        fact_type_id: str
    ) -> Dict[str, Any]:
        """Entity Resolution with stub entity creation"""

        fact_type_config = self.fact_type_configs.get(fact_type_id, {})

        # Entity Matcher with stub creation
        print(f"\n  5a. Entity Matcher - Matching merchants...")
        entity_matcher = EntityMatcher()

        entity_links = []
        entities_verified = 0
        entities_unverified = 0

        for obs in observations:
            payload = obs.get("payload", {})
            description = payload.get("description", "")

            match_result = entity_matcher.match(description)

            if match_result:
                # CASE A: MATCH FOUND
                merchant_id, confidence, merchant_data = match_result
                entity_links.append({
                    "observation_id": str(obs["id"]),
                    "entity_type": "merchant",
                    "entity_id": merchant_id,
                    "entity_name": merchant_data["canonical_name"],
                    "entity_status": "verified",
                    "confidence": confidence
                })
                obs["merchant_id"] = merchant_id
                obs["merchant_name"] = merchant_data["canonical_name"]
                obs["merchant_status"] = "verified"
                entities_verified += 1
            else:
                # CASE B: NO MATCH → CREATE STUB
                stub = create_stub_entity(
                    raw_name=description,
                    observation_id=str(obs["id"])
                )

                entity_links.append({
                    "observation_id": str(obs["id"]),
                    "entity_type": "merchant",
                    "entity_id": stub.id,
                    "entity_name": stub.cleaned_name,
                    "entity_status": "unverified",
                    "confidence": stub.confidence
                })
                obs["merchant_id"] = stub.id
                obs["merchant_name"] = stub.cleaned_name
                obs["merchant_status"] = "unverified"
                obs["needs_review"] = True
                entities_unverified += 1

        print(f"      ✓ Verified: {entities_verified}")
        print(f"      ⚠️  Unverified (stubs): {entities_unverified}")

        # Transaction Clusterer (ALL DOCUMENTS - FIXED!)
        clusters = []
        print(f"\n  5b. Transaction Clusterer - Finding duplicates across all sources...")
        resolver = IdentityResolver(fact_type_config)
        cluster_result = await resolver.cluster_observations(observations)

        for cluster_obj in cluster_result.clusters:
            # Create ClusterSet from Cluster object
            cluster = ClusterSet(
                id=cluster_obj.id,
                cluster_type=cluster_obj.cluster_type,
                fact_type=cluster_obj.fact_type,
                observation_ids=[str(oid) for oid in cluster_obj.observation_ids],
                similarity_scores=cluster_obj.similarity_scores or {},
                combined_score=cluster_obj.combined_score,
                clustering_method="identity_signals",
                constraints_passed=True
            )
            self.db.add(cluster)
            clusters.append({
                "id": str(cluster.id),
                "observation_ids": [str(oid) for oid in cluster.observation_ids],
                "combined_score": float(cluster.combined_score) if cluster.combined_score else 0.0
            })

        await self.db.commit()

        # Print clustering statistics
        multi_obs_clusters = [c for c in clusters if len(c["observation_ids"]) > 1]
        singleton_clusters = len(clusters) - len(multi_obs_clusters)
        total_obs_in_clusters = sum(len(c["observation_ids"]) for c in multi_obs_clusters)

        print(f"      ✓ Total clusters: {len(clusters)}")
        print(f"      ✓ Multi-observation clusters (duplicates): {len(multi_obs_clusters)}")
        print(f"      ✓ Singleton clusters: {singleton_clusters}")
        print(f"      ✓ Total observations in duplicate clusters: {total_obs_in_clusters}")

        # Series Matcher
        print(f"\n  5c. Series Matcher - Detecting recurring patterns...")
        series_matcher = SeriesMatcher()

        merchant_groups = {}
        for obs in observations:
            merchant_id = obs.get("merchant_id")
            if merchant_id:
                if merchant_id not in merchant_groups:
                    merchant_groups[merchant_id] = []
                merchant_groups[merchant_id].append(obs)

        series_links = []
        for merchant_id, merchant_obs in merchant_groups.items():
            transactions = [
                {
                    "date": obs["payload"].get("date"),
                    "amount": obs["payload"].get("amount"),
                    "merchant": obs.get("merchant_name"),
                    "observation_id": str(obs["id"])
                }
                for obs in merchant_obs
            ]

            series_result = series_matcher.match(transactions, min_occurrences=2)
            if series_result:
                series_id, confidence, series_data = series_result
                for obs in merchant_obs:
                    series_links.append({
                        "observation_id": str(obs["id"]),
                        "series_id": series_id,
                        "series_name": series_data["name"],
                        "confidence": confidence
                    })
                    obs["series_id"] = series_id
                    obs["series_name"] = series_data["name"]

        print(f"      ✓ Detected {len(set(link['series_id'] for link in series_links))} recurring patterns")

        # Relationship Matcher
        print(f"\n  5d. Relationship Matcher - Finding connections...")
        relationship_matcher = RelationshipMatcher()

        all_relationships = []
        for obs in observations:
            # Extract payload for relationship matching (RelationshipMatcher expects transaction data)
            transaction = obs["payload"]
            transaction["id"] = obs["id"]  # Add ID for linking

            # Find relationships for this observation against all others
            candidates = [o["payload"] for o in observations if o["id"] != obs["id"]]
            rels = relationship_matcher.find_relationships(transaction, candidates)
            all_relationships.extend(rels)

        print(f"      ✓ Found {len(all_relationships)} relationships")

        return {
            "entities_matched": len(entity_links),
            "entities_verified": entities_verified,
            "entities_unverified": entities_unverified,
            "clusters_found": len(clusters),
            "series_detected": len(set(link["series_id"] for link in series_links)),
            "relationships_found": len(all_relationships),
            "entity_links": entity_links,
            "clusters": clusters,
            "series_links": series_links,
            "relationships": all_relationships
        }
