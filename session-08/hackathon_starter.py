"""
🚀 해커톤 스타터 코드 — 채팅 + RAG + 도구 + Gradio UI 올인원
실행: python hackathon_starter.py
"""
import os, json
from datetime import datetime
import gradio as gr
import chromadb
from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-06-01"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
)
MODEL = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")
EMBED = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-ada-002")

# ─── 프로젝트 설정 ─── 👇 수정하세요!
PROJECT_NAME = "🤖 우리 팀 프로젝트"
SYSTEM_PROMPT = "여기에 AI의 역할과 규칙을 정의하세요."

# ─── RAG ───
chroma = chromadb.Client()
collection = chroma.create_collection(name="project")

def add_doc(doc_id, content, category="general"):
    emb = client.embeddings.create(model=EMBED, input=[content]).data[0].embedding
    collection.add(ids=[doc_id], embeddings=[emb], documents=[content], metadatas=[{"cat": category}])

def search_docs(query, n=3):
    if collection.count() == 0: return []
    emb = client.embeddings.create(model=EMBED, input=[query]).data[0].embedding
    return collection.query(query_embeddings=[emb], n_results=n)["documents"][0]

# ─── 도구 ─── 👇 추가하세요!
def get_time():
    return datetime.now().strftime("%Y년 %m월 %d일 %A %H:%M")

TOOLS = [{"type": "function", "function": {"name": "get_time", "description": "현재 날짜/시간", "parameters": {"type": "object", "properties": {}}}}]
TOOL_MAP = {"get_time": get_time}

# ─── 핵심 로직 ───
def process(msg, history):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    docs = search_docs(msg)
    if docs:
        messages[0]["content"] += f"\n\n[참고]\n" + "\n".join(docs)
    for h in history:
        messages.append(h)
    messages.append({"role": "user", "content": msg})
    r = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS or None, temperature=0.7, max_tokens=800)
    choice = r.choices[0]
    if choice.message.tool_calls:
        messages.append(choice.message)
        for tc in choice.message.tool_calls:
            fn = tc.function.name
            args = json.loads(tc.function.arguments) if tc.function.arguments else {}
            result = TOOL_MAP.get(fn, lambda **kw: "unknown tool")(**args)
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": str(result)})
        final = client.chat.completions.create(model=MODEL, messages=messages, temperature=0.7, max_tokens=800)
        return final.choices[0].message.content
    return choice.message.content

demo = gr.ChatInterface(process, title=PROJECT_NAME, examples=["예시 1", "예시 2"], type="messages", theme=gr.themes.Soft())

if __name__ == "__main__":
    demo.launch(share=True)
