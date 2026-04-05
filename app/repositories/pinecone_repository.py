import os
from typing import List, Dict, Any
from pinecone import Pinecone
from app.repositories.i_vector_repository import IVectorRepository


class PineconeRepository(IVectorRepository):
    def __init__(self):
        api_key = os.getenv("PINECONE_API_KEY")
        index_host = os.getenv("PINECONE_INDEX_HOST")

        if not api_key:
            raise ValueError("❌ Error: PINECONE_API_KEY must be set in .env")
        if not index_host:
            raise ValueError("❌ Error: PINECONE_INDEX_HOST must be set in .env")

        # 初始化客户端
        self.pc = Pinecone(api_key=api_key)
        # 使用 host 直接连接
        self.index = self.pc.Index(host=index_host)

    def upsert_documents(self, index_name: str, documents: List[Dict[str, Any]]) -> None:
        """
        执行上传。
        """
        try:
            response = self.index.upsert(
                vectors=documents,
                namespace=""
            )
            print(f"✅ Success: {response['upserted_count']} chunks synced.")
        except Exception as e:
            print(f"❌ Pinecone Repository Error: {str(e)}")
            raise Exception(f"❌ Pinecone SDK Upsert Failed: {str(e)}")

    def search_similar(self, index_name: str, query_text: str, top_k: int = 4) -> Dict[str, Any]:
        """
        集成检索：先向量化问题，再查询。
        """
        try:
            # 1. 将用户问题转为 Llama 向量
            query_response = self.pc.inference.embed(
                model="llama-text-embed-v2",
                inputs=[query_text],
                parameters={"input_type": "query"}
            )

            # 2. 执行向量检索
            # 注意：新版 SDK 返回的 results 直接可以用，不要加 .to_dict()
            results = self.index.query(
                vector=query_response[0].values,
                top_k=top_k,
                include_metadata=True
            )

            # 直接返回这个对象，QueryService 里的 .get("matches") 依然有效
            return results

        except Exception as e:
            print(f"❌ Pinecone Query Error: {str(e)}")
            raise Exception(f"❌ Pinecone SDK Query Failed: {str(e)}")