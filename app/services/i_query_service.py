from abc import ABC, abstractmethod

class IQueryService(ABC):
    @abstractmethod
    async def answer_question(self, question: str, top_k: int = 4) -> str:
        """
        Receives a question, retrieves context from Pinecone,
        and generates an answer using Gemini.
        """
        pass