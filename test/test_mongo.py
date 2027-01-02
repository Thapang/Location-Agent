import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

client = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=10_000)
client.admin.command("ping")
print("1. Connected")

collection = client["location_agent"]["connection_test"]
inserted = collection.insert_one({"message": "hello"})
print("2. Record created")

print("3. Read back:", collection.find_one({"_id": inserted.inserted_id})["message"])

collection.delete_one({"_id": inserted.inserted_id})
print("4. Record deleted")

collection.drop()
print("5. Test collection removed")
client.close()