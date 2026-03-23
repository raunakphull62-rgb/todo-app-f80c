from supabase import create_client, Client
from typing import Optional
from fastapi import HTTPException
from pydantic import BaseModel
import os

class DatabaseConfig(BaseModel):
    url: str
    key: str

class Database:
    def __init__(self):
        self.config = DatabaseConfig(
            url=os.getenv('SUPABASE_URL'),
            key=os.getenv('SUPABASE_KEY')
        )
        self.supabase: Optional[Client] = None

    def connect(self):
        if not self.supabase:
            try:
                self.supabase = create_client(self.config.url, self.config.key)
            except Exception as e:
                raise HTTPException(status_code=500, detail="Failed to connect to database") from e

    def get_supabase(self):
        if not self.supabase:
            self.connect()
        return self.supabase

    def get_table(self, table_name: str):
        supabase = self.get_supabase()
        return supabase.table(table_name)

database = Database()