"""
🏫 AI 학교 생활 도우미 템플릿
==============================
학교 정보를 RAG로 구축하여 질문에 답변하는 AI를 만들어보세요!

실행 방법:
    python school_helper_template.py
"""

import os
from datetime import datetime
import gradio as gr
import chromadb
from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-06-01"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
)
MODEL = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")
EMBED_MODEL = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-ada-002")

# ============================================================
# 👇 여기를 수정하세요! — 학교 정보를 추가하세요
# ============================================================

SCHOOL_NAME = "OO고등학교"  # 학교 이름을 바꾸세요

SCHOOL_DATA = [
    # 최소 10개 이상 추가하세요!
    {
        "id": "info-01",
        "content": "여기에 학교 정보를 입력하세요. 예: 시간표, 급식, 동아리 등",
        "category": "카테고리",
    },
    {
        "id": "info-02",
        "content": "두 번째 정보",
        "category": "카테고리",
    },
    # ... 더 추가하세요!
]

# ============================================================
# RAG 시스템 구성
# ============================================================

# ChromaDB 초기화
chroma_client = chromadb.Client()
collection = chroma_client.create_collection(name="school_data")


def initialize_database():
    """학교 데이터를 벡터 DB에 저장합니다."""
    print(f"📦 {SCHOOL_NAME} 데이터 로딩 중...")

    for doc in SCHOOL_DATA:
        # 임베딩 생성
        response = client.embeddings.create(model=EMBED_MODEL, input=[doc["content"]])
        embedding = response.data[0].embedding

        # DB에 저장
        collection.add(
            ids=[doc["id"]],
            embeddings=[embedding],
            documents=[doc["content"]],
            metadatas=[{"category": doc["category"]}],
        )

    print(f"✅ {collection.count()}개 문서 저장 완료!")


def search_and_answer(question: str) -> str:
    """질문에 대해 학교 정보를 검색하고 답변합니다."""
    # 1. 질문 임베딩
    q_emb = client.embeddings.create(model=EMBED_MODEL, input=[question]).data[0].embedding

    # 2. 관련 문서 검색
    results = collection.query(query_embeddings=[q_emb], n_results=3)

    if not results["documents"][0]:
        return "관련 정보를 찾을 수 없습니다."

    # 3. 컨텍스트 구성
    context_parts = []
    for i, doc in enumerate(results["documents"][0]):
        cat = results["metadatas"][0][i]["category"]
        context_parts.append(f"[{cat}] {doc}")
    context = "\n\n".join(context_parts)

    # 4. LLM 답변 생성
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": f"""너는 {SCHOOL_NAME}의 AI 도우미야.
아래 제공된 학교 정보를 기반으로만 답변해.
정보가 없는 질문에는 "해당 정보를 찾을 수 없습니다"라고 답해.
친절하고 간결하게 답변해줘. 오늘 날짜: {datetime.now().strftime('%Y년 %m월 %d일 %A')}""",
            },
            {
                "role": "user",
                "content": f"참고 문서:\n{context}\n\n질문: {question}",
            },
        ],
        temperature=0.3,
        max_tokens=500,
    )

    return response.choices[0].message.content


# ============================================================
# Gradio UI
# ============================================================

def on_question(question, history):
    answer = search_and_answer(question)
    return answer


# DB 초기화
initialize_database()

demo = gr.ChatInterface(
    on_question,
    title=f"🏫 {SCHOOL_NAME} AI 도우미",
    description=f"{SCHOOL_NAME}에 대해 무엇이든 물어보세요!",
    examples=[
        "오늘 급식 뭐야?",
        "동아리 활동 언제 해?",
        "도서관 몇 시까지 열어?",
    ],
    type="messages",
    theme=gr.themes.Soft(),
)

if __name__ == "__main__":
    demo.launch(share=True)
