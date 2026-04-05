from abc import ABC, abstractmethod
from sqlalchemy.orm import Session
from app.models.document import Document

class IDocumentRepository(ABC):
    @abstractmethod
    def save(self, db: Session, document: Document) -> Document:
        pass


