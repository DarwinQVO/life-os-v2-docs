"""
Debug Similarity Calculation
Test why clustering returns 0.0 scores
"""

import asyncio
import sys
import json
from pathlib import Path
from datetime import datetime

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.core.database import AsyncSessionLocal
from app.models import Observation
from sqlalchemy import select
import yaml


async def test_similarity():
    """Test similarity calculation on real observations"""

    print("\n" + "="*70)
    print("🔍 DEBUG: SIMILARITY CALCULATION")
    print("="*70)

    # Load fact-type config
    fact_type_path = Path(__file__).parent.parent / "fact-types/finance/transaction.yaml"
    with open(fact_type_path, 'r') as f:
        fact_type_config = yaml.safe_load(f)

    clustering_config = fact_type_config.get('clustering', {})
    print(f"\n📋 Clustering Configuration:")
    for signal in clustering_config.get('identity_signals', []):
        print(f"  - {signal['field']}: comparison={signal.get('comparison', signal.get('method'))}, weight={signal['weight']}, required={signal.get('required')}")

    # Get two observations with same date/amount (potential duplicate)
    db = AsyncSessionLocal()

    try:
        result = await db.execute(
            select(Observation)
            .limit(200)
        )
        observations = result.scalars().all()

        # Find observations with same date and similar amount
        obs_data = []
        for obs in observations:
            payload = json.loads(obs.payload) if isinstance(obs.payload, str) else obs.payload
            obs_data.append({
                "id": obs.id,
                "date": payload.get('date'),
                "amount": payload.get('amount'),
                "description": payload.get('description', ''),
                "payload": payload
            })

        # Find a potential duplicate pair
        print(f"\n🔍 Looking for potential duplicates...")
        for i in range(len(obs_data)):
            for j in range(i + 1, len(obs_data)):
                obs1 = obs_data[i]
                obs2 = obs_data[j]

                # Check if same date and amount
                if (obs1['date'] == obs2['date'] and
                    obs1['amount'] == obs2['amount']):
                    print(f"\n✅ Found potential duplicate pair:")
                    print(f"  Obs1: {obs1['date']} | ${obs1['amount']} | {obs1['description'][:50]}")
                    print(f"  Obs2: {obs2['date']} | ${obs2['amount']} | {obs2['description'][:50]}")

                    # Now test similarity calculation
                    from app.pipeline.cluster.identity_resolver import IdentityResolver
                    resolver = IdentityResolver(fact_type_config)

                    # Prepare observations in expected format
                    obs1_dict = {
                        "id": str(obs1['id']),
                        "payload": obs1['payload'],
                        "claimed_fact_type": "finance_transaction"
                    }
                    obs2_dict = {
                        "id": str(obs2['id']),
                        "payload": obs2['payload'],
                        "claimed_fact_type": "finance_transaction"
                    }

                    # Calculate similarity
                    similarity = resolver._calculate_similarity(obs1_dict, obs2_dict)
                    print(f"\n  📊 Calculated similarity: {similarity}")

                    # Debug each signal
                    print(f"\n  🔍 Signal-by-signal breakdown:")
                    for signal in clustering_config.get('identity_signals', []):
                        field = signal['field']
                        val1 = obs1['payload'].get(field)
                        val2 = obs2['payload'].get(field)
                        print(f"    {field}:")
                        print(f"      Value1: {val1}")
                        print(f"      Value2: {val2}")
                        print(f"      Type1: {type(val1)}")
                        print(f"      Type2: {type(val2)}")

                    return  # Found one pair, that's enough

        print(f"\n⚠️  No exact duplicate pairs found in first 200 observations")
        print(f"   (same date AND same amount)")

    finally:
        await db.close()

    print("\n" + "="*70)


if __name__ == "__main__":
    asyncio.run(test_similarity())
