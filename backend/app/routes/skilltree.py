from fastapi import APIRouter
from app.service.skilltree import get_plan, generate_node_data, generate_or_get_quiz
from app.schemas.skilltree import NodeRequest

router = APIRouter()

@router.get("/get-plan")
async def get_tree():
    """
    Fetch Skill Tree
    """
    tree = await get_plan()
    return tree

@router.post("/api/nodes/generate")
async def get_node_data(request: NodeRequest):
    """
    Fetch Node Data
    """
    node_data = await generate_node_data(request)
    return node_data


@router.get("/api/node/quiz")
async def get_quiz(topic: str):
    """
    Fetch Node Quiz
    """
    print(topic)
    node_quiz = await generate_or_get_quiz(topic)
    return node_quiz