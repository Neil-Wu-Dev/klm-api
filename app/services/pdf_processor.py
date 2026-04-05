import fitz  # PyMuPDF
from typing import List
from app.services.i_pdf_processor import IPdfProcessor

class PdfProcessor(IPdfProcessor):
    def extract_text(self, file_path: str) -> str:
        text = ""
        with fitz.open(file_path) as doc:
            for page in doc:
                text += page.get_text()
        return text

    def create_chunks(self, text: str, chunk_size: int = 500) -> List[str]:
        # 递归字符切分的简化版：按长度切分，保证 AI 处理不溢出
        return [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)]