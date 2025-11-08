import os
import json
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
from dotenv import load_dotenv

print("🔹 Loading environment variables...")
load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_NAME = os.getenv("MONGODB_NAME")

print("MONGODB_URI:", MONGODB_URI)
print("MONGODB_NAME:", MONGODB_NAME)

print("🔹 Connecting to MongoDB Atlas...")
client = MongoClient(MONGODB_URI)
db = client[MONGODB_NAME]
print(" Connected successfully. Fetching data...")

output_dir = "extracted_data"
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

def clean_document(doc):
    """Convert ObjectId and datetime to serializable types."""
    for key, value in doc.items():
        if isinstance(value, ObjectId):
            doc[key] = str(value)
        elif isinstance(value, datetime):
            doc[key] = value.isoformat()
        elif isinstance(value, dict):
            clean_document(value)
        elif isinstance(value, list):
            for i, item in enumerate(value):
                if isinstance(item, dict):
                    clean_document(item)
                elif isinstance(item, ObjectId):
                    value[i] = str(item)
                elif isinstance(item, datetime):
                    value[i] = item.isoformat()
    return doc

collections = db.list_collection_names()
print("Collections found:", collections)

for collection_name in collections:
    collection = db[collection_name]
    documents = list(collection.find())

    documents = [clean_document(doc) for doc in documents]

    output_path = os.path.join(output_dir, f"{collection_name}.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(documents, f, ensure_ascii=False, indent=4)

    print(f"Saved {len(documents)} documents from '{collection_name}' to '{output_path}'")

print(" Data extraction complete! All collections saved in 'extracted_data/' folder.")

