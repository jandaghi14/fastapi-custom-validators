from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field,field_validator,model_validator

app = FastAPI()
todos = []
next_id = 1

class TodoCreate(BaseModel):
    title: str = Field(..., min_length=1,max_length=100)
    description : str | None = Field(default=None, max_length=500)
    priority : int = Field(...,ge=1,le=5)

    @field_validator('title')
    @classmethod
    def title_must_not_be_whitespace(cls,v):
        stripped= v.strip()
        if not stripped:
            raise ValueError('Title cannot be only whitespace')
        return stripped
    
    @field_validator('description')
    @classmethod
    def clean_description(cls,value):
        if value is None:
            return None
        stripped= value.strip()
        if not stripped:
            return None
        return stripped
    
    @model_validator(mode='after')
    @classmethod
    def check_urgent_has_description(cls,todo):
        if todo.priority == 5 and todo.description is None:
            raise ValueError("Urgent todos must have a description")
        return todo
    
class Todo(BaseModel):
    id : int
    title: str = Field(..., min_length=1,max_length=100)
    description : str | None = Field(default=None, max_length=500)
    priority : int = Field(...,ge=1,le=5)
    completed : bool = False
    
    @field_validator('title')
    @classmethod
    def title_must_not_be_whitespace(clas, value):
        stripped = value.strip()
        if not stripped:
            raise ValueError('Title cannot be only whitespace')
        return stripped
    
    @field_validator('description')
    @classmethod
    def clean_description(cls,value):
        if value is None:
            return None
        stripped= value.strip()
        if not stripped:
            return None
        return stripped
    
    @model_validator(mode='after')
    @classmethod
    def check_urgent_has_description(cls, todo):
        if todo.priority == 5 and todo.description is None:
            raise ValueError('Title cannot be only whitespace')
        return todo

@app.post('/todos',status_code=201)
def add_todo(todo: TodoCreate):
    global next_id
    new_todo= Todo(id=next_id, **todo.model_dump())
    todos.append(new_todo)
    next_id+=1
    return new_todo

@app.get('/todos/{todo_id}')
def get_todo_by_id(todo_id:int):
    for todo in todos:
        if todo.id == todo_id:
            return todo
    raise HTTPException(status_code=404,detail="Todo not found")

@app.get('/todos')
def get_all_todos():
    return todos
    
