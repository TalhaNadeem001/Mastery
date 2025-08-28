import json
from app.deps import client, db
from app.utils import get_embedding
from datetime import datetime
from typing import Dict, List, Set

async def find_topic_name(query: str) -> str:
    """
    Async version:
    Checks database to see if topic has been already asked before.
    Uses OpenAI to match or generate a topic name.
    Returns the topic name.
    """

    # Construct prompt
    prompt = f"""
    You are given:
    - A user query: "{query}"

    Task:
    Generate a new, concise topic name that best represents the user query.

    Return only a single topic name as the output
    
    For example:

    Software Engineer
    Chef
    Lawyer
    """

    response = client.responses.create(
        model="gpt-5",
        input=prompt,
        reasoning={"effort": "medium"},
        text={"verbosity": "low"},
    )

    topic_name = response.output_text.strip().lower()

    topic_vector = await get_embedding(topic_name)


    pipeline = [
        {
            "$vectorSearch": {
                "index": "vector_index",
                "queryVector": topic_vector,
                "path": "embedding",
                "numCandidates": 50,
                "limit": 1
            }
        },
        {
            "$project": {
                "name": 1,
                "score": { "$meta": "vectorSearchScore" }
            }
        }
    ]

    cursor = db["topics"].aggregate(pipeline)
    results = await cursor.to_list(length=1)

    if results:
        best_match = results[0]
        score = best_match.get("score", 0)  # Atlas adds similarity score
        print(score)
        if score >= 0.85:
            return best_match["name"]

    # Step 5: Save new topic if no close match
    await db["topics"].insert_one({
        "name": topic_name,
        "embedding": topic_vector,
        "createdAt": datetime.now(),
        "updatedAt": datetime.now()
    })

    print(topic_name)

    return topic_name

def detect_cycles(skill_tree: dict) -> bool:
    """
    Returns True if a cycle is found in the skill tree.
    Uses DFS to detect back edges in the prerequisite graph.
    """
    graph = {}
    for level in skill_tree.get("levels", []):
        for skill in level.get("skills", []):
            graph[skill["id"]] = skill.get("prerequisites", [])

    visited = set()
    stack = set()

    def dfs(node: str) -> bool:
        if node in stack:   # cycle detected
            return True
        if node in visited:
            return False

        visited.add(node)
        stack.add(node)

        for prereq in graph.get(node, []):
            if dfs(prereq):
                return True

        stack.remove(node)
        return False

    # Run DFS for each node
    for node in graph:
        if dfs(node):
            return True

    return False

def break_cycles(skill_tree: dict) -> dict:
    """
    Detects and breaks cycles by removing the most recent prerequisite
    causing the loop.
    """
    graph = {}
    for level in skill_tree.get("levels", []):
        for skill in level.get("skills", []):
            graph[skill["id"]] = skill.get("prerequisites", [])

    visited = set()
    stack = []
    removed_edges = []

    def dfs(node: str):
        if node in stack:  # cycle detected
            # Remove the prereq link that caused this
            prev = stack[-1]
            if node in graph.get(prev, []):
                graph[prev].remove(node)
                removed_edges.append((prev, node))
            return
        if node in visited:
            return

        visited.add(node)
        stack.append(node)

        for prereq in list(graph.get(node, [])):
            dfs(prereq)

        stack.pop()

    for node in graph:
        dfs(node)

    # Apply changes back to skill_tree
    for level in skill_tree.get("levels", []):
        for skill in level.get("skills", []):
            skill["prerequisites"] = graph.get(skill["id"], [])

    if removed_edges:
        print(f"⚠️ Fixed cycles by removing edges: {removed_edges}")

    return skill_tree


def validate_and_fix_skill_tree(skill_tree: dict) -> dict:
    """
    Validates and *fixes* common issues in the skill tree:
    - Removes duplicate IDs
    - Drops invalid prerequisites
    - Limits prereqs to earlier levels
    - Enforces max prereqs
    - Breaks cycles if detected
    """

    seen_ids = set()
    id_to_level = {}
    fixed_levels = []

    # --- Pass 1: Deduplicate IDs ---
    for level in skill_tree.get("levels", []):
        lvl_num = level.get("level")
        fixed_skills = []
        for skill in level.get("skills", []):
            skill_id = skill.get("id")

            if not skill_id or skill_id in seen_ids:
                # Regenerate ID if missing/duplicate
                skill_id = f"{skill.get('category','GEN')[:2].upper()}{lvl_num}{len(fixed_skills)+1}"
                skill["id"] = skill_id

            seen_ids.add(skill_id)
            id_to_level[skill_id] = lvl_num
            fixed_skills.append(skill)

        fixed_levels.append({"level": lvl_num, "skills": fixed_skills})

    skill_tree["levels"] = fixed_levels

    # --- Pass 2: Fix prerequisites ---
    MAX_PREREQS = 3
    for level in skill_tree.get("levels", []):
        lvl_num = level["level"]
        for skill in level["skills"]:
            prereqs = []
            for prereq in skill.get("prerequisites", []):
                if prereq not in id_to_level:
                    continue  # Drop invalid
                if id_to_level[prereq] >= lvl_num:
                    continue  # Drop same/future level
                prereqs.append(prereq)
            # Enforce max prereqs
            skill["prerequisites"] = prereqs[:MAX_PREREQS]

    # --- Pass 3: Fix cycles ---
    if detect_cycles(skill_tree):
        skill_tree = break_cycles(skill_tree)

    return skill_tree

async def get_skill_tree(domain_name: str) -> dict:
    skill_tree = await db["skill_trees"].find_one({"topic": domain_name})
    if skill_tree:
        skill_tree["_id"] = str(skill_tree["_id"])
        return skill_tree

    prompt = f"""
    You are an expert curriculum designer and knowledge engineer.  
    Your task is to create a **comprehensive skill tree** for mastering the domain: "{domain_name}".  

    ### Rules:
    1. The skill tree must progress from **Beginner → Mastery** representing increasing proficiency.   
    2. Each skill must include:
        - `id`: unique short identifier (e.g., DS1, DS2).
        - `name`: the skill name.
        - `category`: broader theme (e.g., Programming, Mathematics, Tools, Theory).
        - `difficulty`: integer 1-5 (relative to other skills; 1 = easiest, 5 = most advanced).
        - `parent_node`: ID of a single parent node that this node builds on. For **Level 1 skills only**, set `parent_node` to null (or omit).
        - `prerequisites`: list of IDs of earlier skills (cannot reference the same level or future levels).  
    3. Each category should appear across **multiple levels**, showing depth in the theme.  
    4. Skills must **build on each other logically**, forming a clear progression with no circular dependencies.  
    5. Ensure the skill tree is **comprehensive**, covering foundational, intermediate, and advanced concepts necessary for mastery in the domain.
    6. Create a lot of skills
    ### Output Format:
    Respond with **only valid JSON** in this structure:
    {{
    "topic": "{domain_name}",
    "levels": [
        {{
        "level": 1,
        "skills": [
            {{
            "id": "DS1",
            "name": "Python Basics",
            "category": "Programming",
            "difficulty": 1,
            "parent_node": null,
            "prerequisites": []
            }},
            {{
            "id": "DS2",
            "name": "Math Foundations",
            "category": "Mathematics",
            "difficulty": 1,
            "parent_node": null,
            "prerequisites": []
            }}
        ]
        }},
        {{
        "level": 2,
        "skills": [
            {{
            "id": "DS3",
            "name": "Data Structures",
            "category": "Programming",
            "difficulty": 2,
            "parent_node": "DS1",
            "prerequisites": ["DS1"]
            }}
        ]
        }}
    ]
    }}
    """

    response = client.responses.create(
        model="gpt-5",
        input=prompt,
        reasoning={"effort": "medium"},
        text={"verbosity": "low"},
    )

    try:
        skill_tree = json.loads(response.output_text.strip())

        # ✅ Run validation before saving
        skill_tree = validate_and_fix_skill_tree(skill_tree)

        result = await db["skill_trees"].insert_one(skill_tree)
        skill_tree["_id"] = str(result.inserted_id)

    except (json.JSONDecodeError, ValueError) as e:
        skill_tree = {
            "error": str(e),
            "raw_output": response.output_text
        }

    return skill_tree