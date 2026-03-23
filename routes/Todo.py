from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from datetime import datetime
from supabase import create_client, Client
from supabase.py import SupabaseError
from auth import validate_token
from schemas.Todo import Todo, TodoCreate, TodoUpdate
from schemas.User import User

supabase_url: str = os.getenv("SUPABASE_URL")
supabase_key: str = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(supabase_url, supabase_key)

todo_router = APIRouter()

class TodoResponse(BaseModel):
    id: int
    title: str
    description: str | None
    completed: bool
    due_date: datetime | None
    user_id: int

@todo_router.get("/todos", response_model=list[TodoResponse])
async def get_all_todos(token: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    try:
        user_id = validate_token(token.credentials)
        data = supabase.from_("todos").select("*").eq("user_id", user_id)
        todos = data.execute()
        return todos.data
    except SupabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@todo_router.get("/todos/{todo_id}", response_model=TodoResponse)
async def get_todo(todo_id: int, token: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    try:
        user_id = validate_token(token.credentials)
        data = supabase.from_("todos").select("*").eq("id", todo_id).eq("user_id", user_id)
        todo = data.execute()
        if not todo.data:
            raise HTTPException(status_code=404, detail="Todo not found")
        return todo.data[0]
    except SupabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@todo_router.post("/todos", response_model=TodoResponse)
async def create_todo(todo: TodoCreate, token: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    try:
        user_id = validate_token(token.credentials)
        data = supabase.from_("todos").insert([{
            "title": todo.title,
            "description": todo.description,
            "completed": todo.completed,
            "due_date": todo.due_date,
            "user_id": user_id
        }])
        todo = data.execute()
        return todo.data[0]
    except SupabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@todo_router.put("/todos/{todo_id}", response_model=TodoResponse)
async def update_todo(todo_id: int, todo: TodoUpdate, token: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    try:
        user_id = validate_token(token.credentials)
        data = supabase.from_("todos").update({
            "title": todo.title,
            "description": todo.description,
            "completed": todo.completed,
            "due_date": todo.due_date
        }).eq("id", todo_id).eq("user_id", user_id)
        todo = data.execute()
        if not todo.data:
            raise HTTPException(status_code=404, detail="Todo not found")
        return todo.data[0]
    except SupabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@todo_router.delete("/todos/{todo_id}")
async def delete_todo(todo_id: int, token: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    try:
        user_id = validate_token(token.credentials)
        data = supabase.from_("todos").delete().eq("id", todo_id).eq("user_id", user_id)
        todo = data.execute()
        if not todo.data:
            raise HTTPException(status_code=404, detail="Todo not found")
        return {"message": "Todo deleted successfully"}
    except SupabaseError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))