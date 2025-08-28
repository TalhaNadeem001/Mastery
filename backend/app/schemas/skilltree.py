from pydantic import BaseModel
from typing import List, Optional

class NodeMetaData(BaseModel):
    id: str
    name: str
    category: str
    difficulty: int
    level: int                 
    prerequisites: List[str] = []  

class NodeRequest(BaseModel):
    node: NodeMetaData
    topic: str