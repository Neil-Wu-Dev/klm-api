from sqlalchemy.orm import Session
from app.models.document import Document
from app.repositories.i_document_repository import IDocumentRepository

class DocumentRepository(IDocumentRepository):
    def save(self, db: Session, document: Document) -> Document:
        db.add(document)
        db.commit()
        db.refresh(document)
        return document


