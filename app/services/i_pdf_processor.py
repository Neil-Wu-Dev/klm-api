from abc import ABC, abstractmethod
from typing import List

class IPdfProcessor(ABC):
    @abstractmethod
    def extract_text(self, file_path: str) -> str:
        """从 PDF 中提取所有文字"""
        pass

    @abstractmethod
    def create_chunks(self, text: str, chunk_size: int = 500) -> List[str]:
        """将长文本切分为小块（Chunking）"""
        pass