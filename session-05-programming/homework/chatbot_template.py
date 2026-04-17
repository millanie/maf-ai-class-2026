"""
🤖 나만의 AI 챗봇 템플릿
========================
이 파일을 수정해서 나만의 챗봇을 만들어보세요!

실행 방법:
    python chatbot_template.py
"""

import os
import gradio as gr
from datetime import datetime
from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-06-01"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
)
MODEL = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")

# ============================================================
# 👇 여기를 수정하세요! — 봇의 성격을 정해주세요
# ============================================================

BOT_NAME = "나만의 봇"  # 봇 이름을 바꿔보세요

SYSTEM_PROMPT = """
너는 [여기에 페르소나를 입력하세요].

규칙:
- [규칙 1]
- [규칙 2]
- [규칙 3]

말투:
- [어떤 말투를 사용할지 설정]
"""

WELCOME_MESSAGE = "안녕! 나는 {name}이야. 무엇이든 물어봐! 😊".format(name=BOT_NAME)

EXAMPLES = [
    "여기에 예시 질문 1",
    "여기에 예시 질문 2",
    "여기에 예시 질문 3",
]

# ============================================================
# 아래는 봇의 핵심 로직입니다 (수정 가능!)
# ============================================================

# 대화 기록 저장용
chat_log = []


def respond(message: str, history: list) -> str:
    """사용자 메시지를 받아 AI 응답을 반환합니다."""

    # 특수 명령어 처리 (보너스 기능!)
    if message.strip() == "/reset":
        history.clear()
        return "🔄 대화가 초기화되었습니다!"

    if message.strip() == "/save":
        save_chat(history)
        return "💾 대화가 저장되었습니다!"

    # 메시지 구성
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for h in history:
        messages.append(h)
    messages.append({"role": "user", "content": message})

    # API 호출
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.8,
            max_tokens=800,
        )
        reply = response.choices[0].message.content

        # 대화 기록 저장
        chat_log.append({"time": datetime.now().isoformat(), "user": message, "bot": reply})

        return reply

    except Exception as e:
        return f"❌ 오류가 발생했습니다: {str(e)}"


def save_chat(history: list) -> None:
    """대화 기록을 파일로 저장합니다 (보너스 기능)."""
    filename = f"chat_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"=== {BOT_NAME} 대화 기록 ===\n\n")
        for entry in chat_log:
            f.write(f"[{entry['time']}]\n")
            f.write(f"👤 User: {entry['user']}\n")
            f.write(f"🤖 Bot: {entry['bot']}\n\n")
    print(f"💾 대화 기록이 {filename}에 저장되었습니다.")


# ============================================================
# Gradio UI
# ============================================================

demo = gr.ChatInterface(
    respond,
    title=f"🤖 {BOT_NAME}",
    description=WELCOME_MESSAGE,
    examples=EXAMPLES,
    type="messages",
    theme=gr.themes.Soft(),
)

if __name__ == "__main__":
    demo.launch(share=True)
