"""
🧩 꼬맨틀(Semantle) 클론 — 단어 유사도 게임
=============================================
정답 단어를 맞춰보세요! 입력한 단어와 정답의 유사도를 알려드립니다.

실행 방법:
    python semantle_template.py
"""

import os
import random
import numpy as np
import gradio as gr
from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-06-01"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
)
EMBEDDING_MODEL = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-ada-002")

# ============================================================
# 👇 정답 단어 목록 — 자유롭게 수정하세요!
# ============================================================

WORD_LISTS = {
    "쉬움": ["사과", "바나나", "딸기", "수박", "포도", "오렌지", "복숭아", "키위"],
    "보통": ["고양이", "우주", "음악", "바다", "학교", "컴퓨터", "여행", "축구"],
    "어려움": ["행복", "자유", "철학", "정의", "시간", "평화", "창의", "용기"],
}

# ============================================================
# 핵심 로직
# ============================================================

# 임베딩 캐시 (같은 단어를 반복 호출하지 않도록)
embedding_cache: dict[str, list[float]] = {}


def get_embedding(text: str) -> list[float]:
    """단어의 임베딩 벡터를 반환합니다 (캐시 사용)."""
    if text not in embedding_cache:
        response = client.embeddings.create(model=EMBEDDING_MODEL, input=[text])
        embedding_cache[text] = response.data[0].embedding
    return embedding_cache[text]


def cosine_similarity(vec1: list[float], vec2: list[float]) -> float:
    """두 벡터의 코사인 유사도를 계산합니다."""
    a = np.array(vec1)
    b = np.array(vec2)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def calculate_score(word: str, target: str) -> float:
    """두 단어의 유사도 점수(0~100)를 반환합니다."""
    emb_word = get_embedding(word)
    emb_target = get_embedding(target)
    similarity = cosine_similarity(emb_word, emb_target)
    # 0~1 → 0~100 스케일 변환 (보통 유사도가 0.6~1.0 범위이므로 조정)
    score = max(0, (similarity - 0.5) * 200)
    return round(min(score, 100), 2)


def get_color_emoji(score: float) -> str:
    """유사도 점수에 따라 색상 이모지를 반환합니다."""
    if score >= 80:
        return "🟢"
    elif score >= 50:
        return "🟡"
    elif score >= 30:
        return "🟠"
    else:
        return "🔴"


# ============================================================
# 게임 상태 관리
# ============================================================

class SemanticGame:
    def __init__(self):
        self.reset("보통")

    def reset(self, difficulty: str = "보통"):
        """새 게임을 시작합니다."""
        words = WORD_LISTS.get(difficulty, WORD_LISTS["보통"])
        self.target = random.choice(words)
        self.attempts: list[tuple[str, float]] = []
        self.difficulty = difficulty
        self.solved = False

    def guess(self, word: str) -> tuple[str, str]:
        """
        단어를 추측하고 결과를 반환합니다.
        Returns: (결과 메시지, 시도 기록 텍스트)
        """
        word = word.strip()
        if not word:
            return "단어를 입력해주세요!", self._format_history()

        if self.solved:
            return "이미 정답을 맞췄습니다! '새 게임'을 눌러주세요.", self._format_history()

        score = calculate_score(word, self.target)
        emoji = get_color_emoji(score)
        self.attempts.append((word, score))

        # 정답 체크
        if word == self.target or score >= 95:
            self.solved = True
            msg = f"🎉 정답! [{len(self.attempts)}번 만에 맞췄습니다!]\n정답: {self.target}"
            return msg, self._format_history()

        msg = f"{emoji} 유사도: {score}/100  (시도 #{len(self.attempts)})"
        return msg, self._format_history()

    def get_hint(self) -> str:
        """힌트를 제공합니다 (보너스 기능)."""
        # TODO: 힌트 로직을 구현해보세요!
        # 아이디어: 정답과 유사도가 높은 단어를 하나 알려주기
        return f"💡 힌트: 이 단어는 '{self.difficulty}' 난이도의 단어입니다."

    def _format_history(self) -> str:
        """시도 기록을 포맷팅합니다."""
        if not self.attempts:
            return "아직 시도한 단어가 없습니다."

        # 유사도 높은 순으로 정렬
        sorted_attempts = sorted(self.attempts, key=lambda x: x[1], reverse=True)

        lines = ["📊 시도 기록 (유사도 높은 순):", "─" * 30]
        for i, (word, score) in enumerate(sorted_attempts, 1):
            emoji = get_color_emoji(score)
            bar = "█" * int(score / 5) + "░" * (20 - int(score / 5))
            lines.append(f"{i:2d}. {emoji} {word:<10s} {bar} {score:6.2f}")
        lines.append(f"\n총 시도 횟수: {len(self.attempts)}회")
        return "\n".join(lines)


# ============================================================
# Gradio UI
# ============================================================

game = SemanticGame()


def on_guess(word):
    msg, history = game.guess(word)
    return msg, history, ""  # 입력창 초기화


def on_new_game(difficulty):
    game.reset(difficulty)
    return f"🎮 새 게임 시작! (난이도: {difficulty})", "아직 시도한 단어가 없습니다.", ""


def on_hint():
    return game.get_hint()


with gr.Blocks(title="🧩 꼬맨틀", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🧩 꼬맨틀 (Semantle Clone)")
    gr.Markdown("정답 단어를 맞춰보세요! 입력한 단어와 정답의 의미적 유사도를 알려드립니다.")

    with gr.Row():
        with gr.Column(scale=2):
            word_input = gr.Textbox(label="단어 입력", placeholder="단어를 입력하세요...", lines=1)
            result_output = gr.Textbox(label="결과", lines=2, interactive=False)

            with gr.Row():
                guess_btn = gr.Button("추측하기 🎯", variant="primary")
                hint_btn = gr.Button("힌트 💡")

            with gr.Row():
                difficulty = gr.Radio(["쉬움", "보통", "어려움"], value="보통", label="난이도")
                new_game_btn = gr.Button("새 게임 🔄")

        with gr.Column(scale=3):
            history_output = gr.Textbox(label="시도 기록", lines=20, interactive=False)

    hint_output = gr.Textbox(label="힌트", visible=True, interactive=False)

    # 이벤트 연결
    guess_btn.click(on_guess, [word_input], [result_output, history_output, word_input])
    word_input.submit(on_guess, [word_input], [result_output, history_output, word_input])
    new_game_btn.click(on_new_game, [difficulty], [result_output, history_output, word_input])
    hint_btn.click(on_hint, [], [hint_output])

if __name__ == "__main__":
    demo.launch(share=True)
