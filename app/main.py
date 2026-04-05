import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware # 导入跨域中间件
from app.api.v1.document_controller import router as doc_router
from app.api.v1.query_controller import router as query_router

app = FastAPI(title="KLM Grounding System")

# --- 关键修改：配置 CORS ---
# 这段代码允许你的前端（localhost:5173）与后端（localhost:8000）通信
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],             # 在开发阶段允许所有来源
    allow_credentials=True,
    allow_methods=["*"],             # 允许所有方法，包括 OPTIONS, POST, GET 等gei
    allow_headers=["*"],             # 允许所有请求头
)

# 注册已有的 Ingestion 路由
app.include_router(doc_router, prefix="/api/v1", tags=["Ingestion"])

# 注册新增的 Query 路由
app.include_router(query_router, prefix="/api/v1", tags=["Query"])

@app.get("/")
def health_check():
    return {"status": "online", "message": "KLM Grounding System is ready"}

if __name__ == "__main__":
    # 注意：这里保持 "main:app" 是因为你的文件叫 main.py
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)