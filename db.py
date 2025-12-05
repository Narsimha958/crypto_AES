# db.py

import base64
from pymongo import MongoClient

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017")
db = client["file_encryptor"]
collection = db["files"]

def save_to_db(filename, key, encrypted_data, decrypted_data=None):
    encoded_encrypted = base64.b64encode(encrypted_data).decode('utf-8')
    encoded_decrypted = base64.b64encode(decrypted_data).decode('utf-8') if decrypted_data else None

    collection.update_one(
        {"filename": filename},
        {"$set": {
            "key": key.decode('utf-8'),
            "encrypted_data": encoded_encrypted,
            "decrypted_data": encoded_decrypted,
        }},
        upsert=True
    )

def get_from_db(filename):
    doc = collection.find_one({"filename": filename})
    if doc:
        return {
            "key": doc["key"],
            "encrypted_data": base64.b64decode(doc["encrypted_data"]),
            "decrypted_data": base64.b64decode(doc["decrypted_data"]) if doc.get("decrypted_data") else None
        }
    return None

def get_all_docs():
    return list(collection.find({}, {"_id": 0}))

# Optional test run
if __name__ == "__main__":
    try:
        print("Connecting to MongoDB...")
        client.server_info()
        print("✅ MongoDB Connected!")
    except Exception as e:
        print("❌ MongoDB Connection Failed:", e)
