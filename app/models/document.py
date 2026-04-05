import uuid
from sqlalchemy import Column, String, Integer, DateTime, BigInteger
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import validates
from datetime import datetime, timezone
from app.core.database import Base

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    guid = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, nullable=False)
    filename = Column(String(255), nullable=False)
    storage_path = Column(String, nullable=False)
    file_size_bytes = Column(BigInteger, nullable=False)
    status = Column(String(20), default="PENDING", nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    @validates('filename')
    def validate_filename(self, key, value):
        if not value.lower().endswith('.pdf'):
            raise ValueError("Entity Error: Only PDF files allowed.")
        return value

    def start_processing(self):
        self.status = "PROCESSING"

    def complete_processing(self):
        self.status = "COMPLETED"