# This would be a separate Python application, possibly running on port 8001
from fastapi import FastAPI, HTTPException

user_app = FastAPI()

@user_app.get("/users/{user_id}")
async def get_user(user_id: int):
    # In a real app, this would query a database
    if user_id == 1:
        return {"user_id": user_id, "username": "alice", "email": "alice@example.com"}
    else:
        raise HTTPException(status_code=404, detail="User not found")

@user_app.post("/users")
async def create_user(user_data: dict):
    # Simulate creating a user
    new_user_id = 101 # Some new ID
    return {"message": "User created successfully", "user_id": new_user_id, **user_data}

# To run this: uvicorn user_service:user_app --port 8001 --reload
