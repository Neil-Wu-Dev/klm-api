from abc import ABC, abstractmethod
from fastapi import UploadFile

class IStorageService(ABC):
    @abstractmethod
    async def save_file(self, file: UploadFile) -> str:
        """将上传的文件保存到本地存储，并返回相对路径"""
        pass