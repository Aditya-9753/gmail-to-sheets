from pydantic import BaseModel
from typing import List

class SyncResponse(BaseModel):
    status: str
    synced: int
    message: str

class SheetPreview(BaseModel):
    rows: List[List[str]]
