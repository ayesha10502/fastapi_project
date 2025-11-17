from pymongo import MongoClient

MONGO_URL = "mongodb://localhost:27017"

client = MongoClient(MONGO_URL)
db = client.todo_db

users_collection = db.users
tasks_collection = db.tasks