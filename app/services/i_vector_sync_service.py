from abc import ABC, abstractmethod
from uuid import UUID
from typing import List

class IVectorSyncService(ABC):
    @abstractmethod
    def sync_document_to_vector_db(self, doc_guid: UUID, chunks: List[str]) -> None:
        """将文档的分块内容同步到向量数据库，并关联 GUID"""
        pass