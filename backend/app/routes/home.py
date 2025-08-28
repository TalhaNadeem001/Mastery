from fastapi import APIRouter, Query, HTTPException
from app.service.home import find_topic_name, get_skill_tree

router = APIRouter()

# Get Requests
@router.get("/study-plans")
async def get_study_plans(query: str = Query(None, description="Topic to generate or fetch a study plan for")):
    """
    Get study plans.  
    - If `topic` is provided: try to find an existing skill tree.  
      If not found, generate a new one.  
    - If no topic: return all study plans (not yet implemented).
    """
    
    if not query:
        raise HTTPException(
            status_code=400,
            detail="Query parameter 'topic' is required"
        )

    try:
        # Step 1: Normalize / resolve topic name
        topic_name = await find_topic_name(query)

        # Step 2: Get or Create skill tree
        tree = await get_skill_tree(topic_name)

        return tree

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching study plan: {str(e)}")
    