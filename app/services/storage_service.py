import os
import shutil
from pathlib import Path
from fastapi import UploadFile
from app.services.i_storage_service import IStorageService

class StorageService(IStorageService):
    def __init__(self):
        self.storage_base = os.getenv("STORAGE_PATH", "./storage")
        # 确保文件夹存在
        Path(self.storage_base).mkdir(parents=True, exist_ok=True)

    async def save_file(self, file: UploadFile) -> str:
        file_path = os.path.join(self.storage_base, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        return file_path