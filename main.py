from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.requests import Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from supabase import create_client, Client
from supabase.py import Auth
from supabase.exceptions import ClientException
from jose import jwt, JWTError
from datetime import datetime, timedelta
import os
import logging

# Load environment variables
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

# Initialize logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Supabase client
supabase_url: str = SUPABASE_URL
supabase_key: str = SUPABASE_KEY
supabase: Client = create_client(supabase_url, supabase_key)

# Initialize FastAPI app
app = FastAPI()

# Initialize CORS
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize JWT auth
security = HTTPBearer()

# Define a function to verify JWT token
def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Define a function to get the current user
async def get_current_user(token: str):
    payload = verify_token(token)
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = supabase.from_("users").select("*").eq("id", user_id).execute()
    if user.data is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user.data[0]

# Define a function to authenticate a user
async def authenticate_user(username: str, password: str):
    user = supabase.from_("users").select("*").eq("username", username).execute()
    if user.data is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    if user.data[0].get("password") != password:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    return user.data[0]

# Define a function to create a JWT token
def create_token(user_id: str):
    payload = {"sub": user_id, "exp": datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)}
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token

# Include routes
from routes import User, Todo

app.include_router(User.router)
app.include_router(Todo.router)

# Define a root endpoint
@app.get("/")
async def root():
    return {"message": "Welcome to the todo app"}

# Define an error handler for JWT errors
@app.exception_handler(JWTError)
async def jwt_error_handler(request: Request, exc: JWTError):
    return JSONResponse(status_code=401, content={"detail": "Invalid token"})

# Define an error handler for Supabase errors
@app.exception_handler(ClientException)
async def supabase_error_handler(request: Request, exc: ClientException):
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})

# Define an error handler for HTTP exceptions
@app.exception_handler(HTTPException)
async def http_error_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})