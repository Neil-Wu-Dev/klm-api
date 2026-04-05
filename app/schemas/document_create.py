from pydantic import BaseModel

class DocumentCreate(BaseModel):
    filename: str
    file_size_bytes: int