from pydantic import BaseModel, ConfigDict
from uuid import UUID

class DocumentResponse(BaseModel):
    guid: UUID
    filename: str
    status: str

    model_config = ConfigDict(from_attributes=True)