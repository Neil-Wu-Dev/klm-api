from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.services.i_query_service import IQueryService
# from app.services.query_service_gemini import QueryService
from app.services.query_service_groq import QueryServiceGroq
from app.repositories.pinecone_repository import PineconeRepository

router = APIRouter()

# 定义请求数据格式
class QueryRequest(BaseModel):
    question: str
    top_k: int = 4

# 依赖注入函数
def get_query_service():
    # 初始化 Repository
    repo = PineconeRepository()
    # 将 Repository 注入 Service
    return QueryServiceGroq(repo)

@router.post("/query")
async def ask_question(
    request: QueryRequest,
    service: IQueryService = Depends(get_query_service)
):
    try:
        # 执行查询
        result = await service.answer_question(
            question=request.question,
            top_k=request.top_k
        )
        return {"question": request.question, "answer": result}
    except Exception as e:
        # 捕获并返回错误信息
        raise HTTPException(status_code=500, detail=str(e))