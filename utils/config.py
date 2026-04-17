"""
공통 유틸리티 — 모든 노트북에서 import해서 사용합니다.

사용법:
    import sys; sys.path.append("..")
    from utils.config import get_client, get_embedding_client
"""

import os
from dotenv import load_dotenv
from openai import AzureOpenAI

# 프로젝트 루트의 .env 파일 로드
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))


def get_client() -> AzureOpenAI:
    """Azure OpenAI 채팅 클라이언트를 반환합니다."""
    return AzureOpenAI(
        api_key=os.getenv("AZURE_OPENAI_KEY"),
        api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-06-01"),
        azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    )


def chat(
    messages: list[dict],
    temperature: float = 0.7,
    max_tokens: int = 1024,
    model: str | None = None,
    tools: list | None = None,
) -> str:
    """간편하게 채팅 완성을 호출합니다."""
    client = get_client()
    deployment = model or os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")
    kwargs = dict(
        model=deployment,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    if tools:
        kwargs["tools"] = tools
    response = client.chat.completions.create(**kwargs)
    return response.choices[0].message


def get_embedding(texts: list[str]) -> list[list[float]]:
    """텍스트 리스트의 임베딩 벡터를 반환합니다."""
    client = get_client()
    deployment = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-ada-002")
    response = client.embeddings.create(model=deployment, input=texts)
    return [d.embedding for d in response.data]
