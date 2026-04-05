import os
from uuid import UUID
from typing import List
from pinecone import Pinecone
from app.repositories.i_vector_repository import IVectorRepository
from app.services.i_vector_sync_service import IVectorSyncService


class VectorSyncService(IVectorSyncService):
    def __init__(self, vector_repo: IVectorRepository):
        self.vector_repo = vector_repo
        self.index_name = os.getenv("PINECONE_INDEX_NAME")
        # 初始化 Pinecone 用于获取向量
        self.pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

    def sync_document_to_vector_db(self, doc_guid: UUID, chunks: List[str]) -> None:
        if not self.index_name:
            raise ValueError("PINECONE_INDEX_NAME is not set")

        # --- 核心修复：分批生成向量 ---
        # 因为 Llama Inference 限制单次请求最多 96 个 inputs
        inference_batch_size = 90  # 设置为 90 留一点余量
        all_embeddings = []

        try:
            for i in range(0, len(chunks), inference_batch_size):
                batch_chunks = chunks[i: i + inference_batch_size]
                print(f"📡 正在为第 {i} 到 {i + len(batch_chunks)} 个文本块生成 Llama 向量...")

                batch_embeddings = self.pc.inference.embed(
                    model="llama-text-embed-v2",
                    inputs=batch_chunks,
                    parameters={"input_type": "passage", "truncate": "END"}
                )
                all_embeddings.extend(batch_embeddings)

            print(f"✅ 成功生成全部 {len(all_embeddings)} 个向量")

        except Exception as e:
            print(f"❌ Llama Embedding 生成失败: {str(e)}")
            raise e

        # --- 准备上传数据 ---
        vectors_to_upsert = []
        for i, emb in enumerate(all_embeddings):
            vectors_to_upsert.append({
                "id": f"{str(doc_guid)}#{i}",
                "values": emb.values,  # 1024 维真实向量
                "metadata": {
                    "text": chunks[i],
                    "document_guid": str(doc_guid)
                }
            })

        # --- 分批上传到 Pinecone 索引 ---
        # 这里维持原有的 100 批次限制（UPSERT 的限制和 INFERENCE 的限制不一样）
        upsert_batch_size = 100
        for i in range(0, len(vectors_to_upsert), upsert_batch_size):
            batch = vectors_to_upsert[i: i + upsert_batch_size]
            self.vector_repo.upsert_documents(self.index_name, batch)