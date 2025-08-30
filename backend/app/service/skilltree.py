import json
from app.deps import client, db

async def get_plan() -> dict:
    """
    Generates a comprehensive skill tree (DAG) for a given domain using OpenAI Responses API.
    Returns the JSON as a Python dictionary.
    """
    # Check if skill tree already exists
    skill_tree = await db["skill_trees"].find_one({"topic": "backend engineer"})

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

    Return the response in strict JSON with three fields:
    - "overview": a short paragraph
    - "checklist": a list of steps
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
                "levels.$[lvl].skills.$[skill].checklist": node_data["checklist"]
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
    
async def generate_or_get_quiz(topic) -> dict:

    quiz = await db["quizzes"].find_one({"topic": topic})
    if not quiz:
        prompt = f"""
        You are an expert educator. I want you to generate a high-quality quiz that tests a learner's understanding of the topic: {topic}.

        The quiz should:
        1. Cover a full range of difficulty — from beginner to advanced — to test general understanding of the subject.
        - ~20% basic recall questions (definitions, facts).
        - ~30% conceptual understanding questions (explain ideas, compare concepts).
        - ~30% applied problem-solving questions (realistic use-cases, scenarios).
        - ~20% critical thinking questions (edge cases, design, evaluation).

        2. Use only Multiple Choice Questions (with plausible distractors that test misconceptions):

        3. Provide **answers + detailed explanations** for each question so the learner can understand why an option is correct or incorrect.

        4. Include real-world context whenever possible to make the questions practical, not just theoretical.

        5. Ensure the questions progressively build in difficulty and assess different levels of Bloom's taxonomy (Remember, Understand, Apply, Analyze, Evaluate, Create).

        Format:
        - Question
        - Options (if applicable)
        - Correct Answer
        - Explanation

        ### Output Format:
        Respond with **only valid JSON** in this structure:

        {
            {
            "topic": "Databases",
            "quiz": [
                {
                "id": 1,
                "level": "basic",
                "type": "multiple_choice",
                "question": "What is the main purpose of a primary key in a database table?",
                "options": [
                    "To allow duplicate rows",
                    "To uniquely identify each record",
                    "To speed up queries only",
                    "To enforce foreign key constraints"
                ],
                "answer": 1,
                "explanation": "A primary key uniquely identifies each record in a table. It cannot contain NULL values and must be unique."
                },
                {
                "id": 2,
                "level": "conceptual",
                "type": "true_false",
                "question": "In a LEFT JOIN, all rows from the right table are always returned.",
                "answer": False,
                "explanation": "A LEFT JOIN returns all rows from the left table and only the matching rows from the right table."
                },
                {
                "id": 3,
                "level": "applied",
                "type": "short_answer",
                "question": "Write a SQL query to find customers who have not placed an order in the last 6 months.",
                "answer": "SELECT * FROM customers c WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id AND o.order_date > NOW() - INTERVAL '6 months');",
                "explanation": "We use a NOT EXISTS subquery to check for customers with no recent orders."
                },
                {
                "id": 4,
                "level": "critical_thinking",
                "type": "scenario",
                "question": "You notice that in your database design, customer addresses are stored repeatedly in multiple tables. What problem does this design cause and how can it be fixed?",
                "answer": "This causes data redundancy and update anomalies. The solution is to normalize the schema by extracting addresses into a separate table and linking with foreign keys.",
                "explanation": "Storing repeated data violates 2NF. Normalization improves consistency and reduces storage issues."
                }
            ]
            }
        }
        """
        print("generating")
        response = client.responses.create(
            model="gpt-5",
            input=prompt,
            reasoning={"effort": "medium"},
            text={"verbosity": "low"},
        )

        try:
            node_data = json.loads(response.output_text.strip())

            # --- Update DB ---
            quiz = await db["quizzes"].insert_one(node_data)
            node_data["_id"] = str(quiz.inserted_id)
            return {"node_data": node_data}

        except (json.JSONDecodeError, ValueError) as e:
            return {
                "error": str(e),
                "raw_output": response.output_text
            }
    
    quiz["_id"] = str(quiz["_id"])
    return {"node_data": quiz}

def find_skill(skill_tree, skill_id):
    for level in skill_tree.get("levels", []):
        for skill in level.get("skills", []):
            if skill.get("id") == skill_id:
                if "overview" in skill and "checklist" in skill and "resources" in skill:
                    return True
    return False