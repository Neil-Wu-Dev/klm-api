import google.generativeai as genai
import os
from dotenv import load_dotenv
from app.services.i_query_service import IQueryService
from app.repositories.i_vector_repository import IVectorRepository

load_dotenv()


class QueryService(IQueryService):
    def __init__(self, vector_repo: IVectorRepository):
        self.vector_repo = vector_repo
        api_key = os.getenv("GEMINI_API_KEY")
        index_name = os.getenv("PINECONE_INDEX_NAME")

        if not api_key:
            raise ValueError("CRITICAL ERROR: GEMINI_API_KEY is missing!")

        genai.configure(api_key=api_key)

        # --- 核心逻辑：动态寻找可用模型，彻底解决 404 ---
        self.model = None
        try:
            # 获取当前 API Key 允许的所有支持 generateContent 的模型
            available_models = [
                m.name for m in genai.list_models()
                if 'generateContent' in m.supported_generation_methods
            ]

            # 定义一个你想要的优先级顺序
            priority_list = [
                'models/gemini-2.0-flash',
                'models/gemini-1.5-flash',
                'models/gemini-1.5-pro',
                'models/gemini-pro'
            ]

            # 1. 尝试按优先级匹配
            for target in priority_list:
                if target in available_models:
                    self.model = genai.GenerativeModel(target)
                    print(f"✅ Auto-Selected Model: {target}")
                    break

            # 2. 如果优先级列表全军覆没，直接抓取列表里第一个能用的
            if not self.model and available_models:
                self.model = genai.GenerativeModel(available_models[0])
                print(f"⚠️ Using fallback model: {available_models[0]}")

            if not self.model:
                raise ValueError("No available Gemini models found for this API Key.")


        except Exception as e:

            print(f"❌ Error during model discovery: {str(e)}")

            # 不要猜名字，直接抛出一个清晰的自定义错误，或者保持 None

            # 这样在 answer_question 调用时可以安全捕获

            raise RuntimeError(f"Failed to initialize any Gemini model: {e}")

        self.index_name = index_name

    async def answer_question(self, question: str, top_k: int = 4) -> str:
        # 1. Retrieval
        try:
            search_results = self.vector_repo.search_similar(
                index_name=self.index_name,
                query_text=question,
                top_k=top_k
            )
        except Exception as e:
            return f"Vector DB Error: {str(e)}"

        # 2. Context Extraction
        # 注意：这里直接兼容 Pinecone 返回的 QueryResponse 对象
        matches = search_results.get("matches", [])
        context_list = [m.get("metadata", {}).get("text", "") for m in matches]
        context_block = "\n\n---\n\n".join(filter(None, context_list))

        if not context_block:
            context_block = "No direct reference found in KLM local documents."

        # 3. Prompt (保持你的原始 Prompt)
        prompt = f"Context: {context_block}\n\nQuestion: {question}\n\nAnswer strictly based on context:"

        # 4. Generation
        try:
            response = self.model.generate_content(prompt)

            if response and hasattr(response, 'text'):
                return response.text
            return "System Error: Received empty response from AI."

        except Exception as e:
            # 如果报 429 (Quota)，说明频率太高，需要等待
            print(f"Generation Error: {str(e)}")
            return f"An error occurred: {str(e)}"