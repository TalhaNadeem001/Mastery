import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from openai import OpenAI

load_dotenv()

# OpenAI client
client = OpenAI(api_key=os.getenv("CHATGPT_API_KEY"))

# Mongo client
dbclient = AsyncIOMotorClient(os.getenv("DATABASE_URL"))
db = dbclient["mydb"]