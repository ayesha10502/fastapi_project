from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from bson import ObjectId

from models import UserCreate, UserResponse, Task
from authentication import create_token, hash_password, verify_password, get_current_user
from database import users_collection, tasks_collection

app = FastAPI()


# -------------------- USER AUTH --------------------

@app.post("/signup", response_model=UserResponse)
def signup(user: UserCreate):
    if users_collection.find_one({"username": user.username}):
        raise HTTPException(400, "Username already exists")

    users_collection.insert_one({
        "username": user.username,
        "email": user.email,
        "password": hash_password(user.password)
    })

    return {"username": user.username, "email": user.email}


@app.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    user = users_collection.find_one({"username": form.username})

    if not user or not verify_password(form.password, user["password"]):
        raise HTTPException(401, "Incorrect username or password")

    token = create_token({"sub": user["username"]})

    return {"access_token": token, "token_type": "bearer"}


# -------------------- TASK ROUTES --------------------

@app.post("/tasks")
def create_task(task: Task, current_user=Depends(get_current_user)):
    task_data = task.dict()
    task_data["user"] = current_user["username"]

    result = tasks_collection.insert_one(task_data)
    task_data["id"] = str(result.inserted_id)

    return task_data


@app.get("/tasks")
def get_tasks(current_user=Depends(get_current_user)):
    tasks = tasks_collection.find({"user": current_user["username"]})
    result = []

    for t in tasks:
        t["id"] = str(t["_id"])
        del t["_id"]
        result.append(t)

    return result


@app.put("/tasks/{task_id}")
def update_task(task_id: str, task: Task, current_user=Depends(get_current_user)):
    _id = ObjectId(task_id)

    existing = tasks_collection.find_one({"_id": _id, "user": current_user["username"]})
    if not existing:
        raise HTTPException(404, "Task not found")

    tasks_collection.update_one({"_id": _id}, {"$set": task.dict()})

    updated = tasks_collection.find_one({"_id": _id})
    updated["id"] = str(updated["_id"])
    del updated["_id"]

    return updated


@app.delete("/tasks/{task_id}")
def delete_task(task_id: str, current_user=Depends(get_current_user)):
    result = tasks_collection.delete_one({
        "_id": ObjectId(task_id),
        "user": current_user["username"]
    })

    if result.deleted_count == 0:
        raise HTTPException(404, "Task not found")

    return {"message": "Task deleted"}


@app.patch("/tasks/{task_id}/complete")
def mark_task_completed(task_id: str, current_user=Depends(get_current_user)):
    _id = ObjectId(task_id)

    existing = tasks_collection.find_one({"_id": _id, "user": current_user["username"]})
    if not existing:
        raise HTTPException(404, "Task not found")

    tasks_collection.update_one({"_id": _id}, {"$set": {"completed": True}})

    updated = tasks_collection.find_one({"_id": _id})
    updated["id"] = str(updated["_id"])
    del updated["_id"]

    return updated
