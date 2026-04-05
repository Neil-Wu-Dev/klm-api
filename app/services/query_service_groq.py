import os
from openai import AsyncOpenAI  # 请确保执行了 pip install openai
from dotenv import load_dotenv
from app.services.i_query_service import IQueryService
from app.repositories.i_vector_repository import IVectorRepository

load_dotenv()


class QueryServiceGroq(IQueryService):
    def __init__(self, vector_repo: IVectorRepository):
        self.vector_repo = vector_repo

        # 1. 配置获取
        api_key = os.getenv("GROQ_API_KEY")
        self.index_name = os.getenv("PINECONE_INDEX_NAME")

        if not api_key:
            raise ValueError("CRITICAL ERROR: GROQ_API_KEY is missing!")

        # 2. 初始化客户端 (使用 OpenAI 兼容模式，Groq 官方推荐)
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1"
        )

        # 3. 指定模型。在 Groq 中，Llama-3.3-70b-versatile 是目前性能与稳定性的最佳平衡。
        # 不使用动态查找逻辑，因为 Groq 模型名称非常稳定，不会像 Gemini 那样频繁失效导致 404。
        self.model_name = "llama-3.3-70b-versatile"
        print(f"✅ QueryServiceGroq Initialized. Using model: {self.model_name}")

    async def answer_question(self, question: str, top_k: int = 4) -> str:
        # --- 第一步：检索向量数据库 (Pinecone) ---
        try:
            search_results = self.vector_repo.search_similar(
                index_name=self.index_name,
                query_text=question,
                top_k=top_k
            )
        except Exception as e:
            return f"Vector DB Error: {str(e)}"

        # --- 第二步：提取上下文 ---
        matches = search_results.get("matches", [])
        context_list = [m.get("metadata", {}).get("text", "") for m in matches]
        context_block = "\n\n---\n\n".join(filter(None, context_list))

        if not context_block:
            context_block = "No direct reference found in KLM local documents."

        # --- 第三步：生成回答 (Groq) ---
        try:
            # 参考 Playground 格式，使用 System Message 增强指令遵循力
            response = await self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a professional assistant for KLM project. Answer strictly based on the provided context."
                    },
                    {
                        "role": "user",
                        "content": f"Context: {context_block}\n\nQuestion: {question}\n\nAnswer:"
                    }
                ],
                # 调低随机性，确保回答的稳定性
                temperature=0.1,
                max_tokens=2048
            )

            # 稳健性检查
            if response.choices and response.choices[0].message.content:
                return response.choices[0].message.content

            return "System Error: Received an empty response from Groq."

        except Exception as e:
            # 捕获 429 或其他网络异常
            print(f"Groq API Error: {str(e)}")
            return f"An error occurred: {str(e)}"