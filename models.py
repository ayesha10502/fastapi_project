from pydantic import BaseModel, constr

class UserCreate(BaseModel):
    username : str
    email :str
    password :constr(min_length = 8, max_length = 72)

class UserResponse(BaseModel):
    username : str
    email :str

class Task(BaseModel):
    title : str
    description : str | None = None
    category : str | None = None
    completed :  bool = False