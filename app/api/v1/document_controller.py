from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from app.core.deps import get_db
from app.schemas.document_create import DocumentCreate
from app.schemas.document_response import DocumentResponse

# 存储与解析
from app.services.storage_service import StorageService
from app.services.pdf_processor import PdfProcessor

# 数据库与仓库
from app.repositories.document_repository import DocumentRepository
from app.repositories.pinecone_repository import PineconeRepository  # 导入向量仓库

# 业务逻辑服务
from app.services.vector_sync_service import VectorSyncService  # 导入向量同步服务
from app.services.ingestion_service import IngestionService

router = APIRouter()


@router.post("/ingest", response_model=DocumentResponse)
async def ingest_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    # --- 1. 准备基础设施依赖 ---
    storage_service = StorageService()
    pdf_processor = PdfProcessor()

    # --- 2. 准备数据持久化依赖 ---
    repo = DocumentRepository()  # PostgreSQL 仓库
    vector_repo = PineconeRepository()  # Pinecone 仓库

    # --- 3. 准备向量同步服务 ---
    # 注意：因为你的 Pinecone 自动做 Embedding，所以这里不需要传入 EmbeddingService
    vector_sync = VectorSyncService(vector_repo)

    # --- 4. 组装核心业务逻辑 Service ---
    # 注入：Postgres仓库, PDF处理器, 向量同步服务
    service = IngestionService(repo, pdf_processor, vector_sync)

    # --- 5. 执行流程 ---

    # A. 物理保存文件到 ./storage
    saved_path = await storage_service.save_file(file)

    # B. 构造 DTO
    upload_data = DocumentCreate(
        filename=file.filename,
        file_size_bytes=file.size if file.size else 0
    )

    # C. 调用 IngestionService 完成全套动作：
    # 提取文本 -> 保存DB -> 同步Pinecone -> 更新状态
    return await service.process_upload(db, upload_data, saved_path)