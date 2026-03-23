from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from supabase import create_client, Client
from supabase.py import Database
from auth import verify_jwt
from schemas.User import UserCreate, UserRead
from config import SUPABASE_URL, SUPABASE_KEY

supabase_url: str = os.getenv("SUPABASE_URL", SUPABASE_URL)
supabase_key: str = os.getenv("SUPABASE_KEY", SUPABASE_KEY)
supabase: Client = create_client(supabase_url, supabase_key)

router = APIRouter()

class User(BaseModel):
    username: str
    password: str

@router.post("/users/")
async def create_user(user: UserCreate):
    try:
        data = supabase.from_("users").insert([user.dict()]).execute()
        return {"id": data[0]["id"], "username": data[0]["username"]}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/users/")
async def read_users(token: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    try:
        payload = verify_jwt(token.credentials)
        data = supabase.from_("users").select("id, username").execute()
        return [UserRead(**user) for user in data]
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))

@router.get("/users/{user_id}")
async def read_user(user_id: int, token: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    try:
        payload = verify_jwt(token.credentials)
        data = supabase.from_("users").select("id, username").eq("id", user_id).execute()
        if data:
            return UserRead(**data[0])
        else:
            raise HTTPException(status_code=404, detail="User not found")
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))

@router.put("/users/{user_id}")
async def update_user(user_id: int, user: UserCreate, token: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    try:
        payload = verify_jwt(token.credentials)
        data = supabase.from_("users").update([user.dict()]).eq("id", user_id).execute()
        if data:
            return {"id": data[0]["id"], "username": data[0]["username"]}
        else:
            raise HTTPException(status_code=404, detail="User not found")
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))

@router.delete("/users/{user_id}")
async def delete_user(user_id: int, token: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    try:
        payload = verify_jwt(token.credentials)
        data = supabase.from_("users").delete().eq("id", user_id).execute()
        if data:
            return {"message": "User deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="User not found")
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))