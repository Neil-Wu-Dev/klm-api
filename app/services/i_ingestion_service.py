from abc import ABC, abstractmethod
from sqlalchemy.orm import Session
from app.schemas.document_create import DocumentCreate
from app.models.document import Document

class IIngestionService(ABC):
    @abstractmethod
    def process_upload(self, db: Session, schema: DocumentCreate, local_path: str) -> Document:
        pass