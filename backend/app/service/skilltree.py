import json
from app.deps import client, db

async def get_plan() -> dict:
    """
    Generates a comprehensive skill tree (DAG) for a given domain using OpenAI Responses API.
    Returns the JSON as a Python dictionary.
    """
    # Check if skill tree already exists
    skill_tree = await db["skill_trees"].find_one({"topic": "software engineer"})

    # Convert ObjectId to string for existing entries
    skill_tree["_id"] = str(skill_tree["_id"])
    return skill_tree

async def generate_node_data(request) -> dict:
    node = request.node
    topic = request.topic

    # --- Check DB first if node already has data ---
    skill_tree = await db["skill_trees"].find_one(
        {"topic": topic, "levels.level": node.level, "levels.skills.id": node.id},
        {"levels.$": 1}  # project only the level containing this node
    )

    if skill_tree:
        # locate the specific skill
        level = skill_tree["levels"][0]
        skill = next((s for s in level["skills"] if s["id"] == node.id), None)
        if skill and all([
            skill.get("overview") is not None,
            skill.get("checklist") is not None,
            skill.get("resources") is not None
        ]):
            return {
                "message": "Node data already exists",
                "node_data": {
                    "overview": skill["overview"],
                    "checklist": skill["checklist"],
                    "resources": skill["resources"]
                }
            }

    # --- If not found, generate via GPT ---
    prompt = f"""
    You are an expert curriculum designer and teacher.

    The following is metadata about a learning node in a skill tree:

    Name: {node.name}
    Category: {node.category}
    Difficulty (1=Beginner, 5=Expert): {node.difficulty}
    Prerequisites: {", ".join(node.prerequisites) if node.prerequisites else "None"}

    Task:
    1. Provide a clear explanation of what this node ({node.name}) is about and why it matters.
    2. Generate a step-by-step checklist of what a learner should do to complete this node. 
    - Checklist items must be actionable and specific.
    - Order steps logically from beginner-friendly to more challenging.
    3. For each checklist item, suggest 1-2 high-quality resources (free if possible).

    Return the response in strict JSON with three fields:
    - "overview": a short paragraph
    - "checklist": a list of steps
    - "resources": a list of objects where each object maps a checklist step to suggested resources
    """

    response = client.responses.create(
        model="gpt-5-nano",
        input=prompt,
        reasoning={"effort": "medium"},
        text={"verbosity": "low"},
    )

    try:
        node_data = json.loads(response.output_text.strip())

        # --- Update DB ---
        await db["skill_trees"].update_one(
            {"topic": topic, "levels.level": node.level, "levels.skills.id": node.id},
            {"$set": {
                "levels.$[lvl].skills.$[skill].overview": node_data["overview"],
                "levels.$[lvl].skills.$[skill].checklist": node_data["checklist"],
                "levels.$[lvl].skills.$[skill].resources": node_data["resources"]
            }},
            array_filters=[
                {"lvl.level": node.level},
                {"skill.id": node.id}
            ]
        )

        return {"node_data": node_data}

    except (json.JSONDecodeError, ValueError) as e:
        return {
            "error": str(e),
            "raw_output": response.output_text
        }



    

def find_skill(skill_tree, skill_id):
    for level in skill_tree.get("levels", []):
        for skill in level.get("skills", []):
            if skill.get("id") == skill_id:
                if "overview" in skill and "checklist" in skill and "resources" in skill:
                    return True
    return False