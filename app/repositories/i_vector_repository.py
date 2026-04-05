from abc import ABC, abstractmethod
from typing import List, Dict, Any

class IVectorRepository(ABC):
    @abstractmethod
    def upsert_documents(self, index_name: str, documents: List[Dict[str, Any]]) -> None:
        """Upload raw text and metadata to be embedded by the database"""
        pass

    @abstractmethod
    def search_similar(self, index_name: str, query_text: str, top_k: int = 4) -> Dict[str, Any]:
        """Search for the most relevant documents using raw text"""
        pass