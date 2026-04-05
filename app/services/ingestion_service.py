from sqlalchemy.orm import Session
from app.models.document import Document
from app.schemas.document_create import DocumentCreate
from app.repositories.i_document_repository import IDocumentRepository
from app.services.i_ingestion_service import IIngestionService
from app.services.i_pdf_processor import IPdfProcessor
from app.services.i_vector_sync_service import IVectorSyncService # 新增导入接口

class IngestionService(IIngestionService):
    def __init__(
        self,
        repo: IDocumentRepository,
        pdf_processor: IPdfProcessor,
        vector_sync: IVectorSyncService # 注入向量同步服务
    ):
        self.repo = repo
        self.pdf_processor = pdf_processor
        self.vector_sync = vector_sync

    async def process_upload(self, db: Session, schema: DocumentCreate, storage_path: str) -> Document:
        # 1. 提取文本并分块 (Domain Logic)
        raw_text = self.pdf_processor.extract_text(storage_path)
        chunks = self.pdf_processor.create_chunks(raw_text)
        print(f"DEBUG: PDF解析完成，生成 {len(chunks)} 个文本块")

        # 2. 创建 Rich Model 实例并设置初始状态
        doc = Document(
            filename=schema.filename,
            file_size_bytes=schema.file_size_bytes,
            storage_path=storage_path
        )
        doc.start_processing() # 调用模型内部方法改变状态

        # 3. 持久化到 PostgreSQL (获取 GUID)
        saved_doc = self.repo.save(db, doc)

        # 4. 同步到向量数据库 (Pinecone)
        # 我们使用 Postgres 返回的唯一 guid 作为关联键
        try:
            self.vector_sync.sync_document_to_vector_db(saved_doc.guid, chunks)
            # 5. 同步成功，更新模型状态
            saved_doc.complete_processing()
            self.repo.save(db, saved_doc)
        except Exception as e:
            print(f"ERROR: 向量同步失败: {str(e)}")
            # 这里可以扩展错误处理逻辑，比如 doc.mark_as_failed()
            raise e

        return saved_doc