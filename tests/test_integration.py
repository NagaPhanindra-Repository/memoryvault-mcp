"""Integration test example - demonstrates full tool flow."""

import asyncio
import json
from src.utils.db_connection import db_connection
from src.data.repositories import FeatureMemoryRepository
from src.schemas.tool_schemas import ResolveFeatureMemoryInput
from src.tools import resolve_feature_memory


async def test_integration_resolve():
    """
    Integration test for resolve_feature_memory.
    
    Prerequisites:
    - Database must be running
    - .env must be configured
    - Database must have test data
    """
    print("Initializing database connection...")
    await db_connection.initialize()
    
    try:
        print("Testing resolve_feature_memory tool...")
        
        async with db_connection.get_session() as session:
            repo = FeatureMemoryRepository(session)
            
            # Replace with actual test data from your database
            input_data = ResolveFeatureMemoryInput(
                storyKey="PROJ-123",  # Replace with real story key
                userId="test-user-id"  # Replace with real user ID
            )
            
            result = await resolve_feature_memory(input_data, repo)
            
            print("\nResult:")
            print(json.dumps(result, indent=2))
            
            assert result is not None
            assert "results" in result
            assert "confidence" in result
            
            print("\n✅ Integration test passed!")
    
    except Exception as e:
        print(f"\n❌ Integration test failed: {e}")
        raise
    
    finally:
        await db_connection.close()
        print("Database connection closed.")


if __name__ == "__main__":
    asyncio.run(test_integration_resolve())
