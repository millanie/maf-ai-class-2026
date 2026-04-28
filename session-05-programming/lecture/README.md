# 5회차 — AI 프로그래밍 실습

## 📅 일시: 5/30(토) 10:00~13:00

## 🎯 학습 목표

1. Azure OpenAI Python SDK 설치 및 설정
2. API 키/엔드포인트 설정 후 첫 Completion 실행
3. 프롬프트로 텍스트 생성, 이미지 분석, Q&A 봇 만들기

---

## 📊 강의 흐름 (PPT 슬라이드 가이드)

### 1. 환경 세팅 (20분)

**핵심 내용:**
- GitHub Codespaces 접속 방법
- 터미널에서 `pip install openai` 실행
- `.env` 파일 설정: API 키, 엔드포인트
- 보안 주의사항: API 키를 코드에 직접 쓰면 안 되는 이유

**슬라이드 아이디어:**
- Codespace 접속 스크린샷 단계별 가이드
- `.env` 파일 설정 예시
- "API 키가 유출되면?" — 실제 사례 소개

### 2. 첫 API 호출 (30분)

**핵심 내용:**
- `client.chat.completions.create()` 구조 설명
- 메시지 구조: `system`, `user`, `assistant` 역할
- 주요 파라미터:
  - `temperature`: 0(정확) ~ 1(창의)
  - `max_tokens`: 답변 최대 길이
  - `top_p`: 확률 분포 조절

**슬라이드 아이디어:**
- API 호출 코드 한 줄 한 줄 설명
- temperature에 따른 결과 비교 시각화

### 3. 코드 예시 실습 (40분)

**데모 & 따라하기:**
- 텍스트 생성: 학교 소개 글 자동 작성
- 이미지 분석: 사진 업로드 → 설명 생성 (GPT-4o Vision)
- Q&A 봇: 대화 히스토리를 유지하는 간단한 봇

### 4. 나만의 봇 만들기 (30분)

**개인 실습:**
- 학생 각자 원하는 페르소나의 봇 제작
- 시스템 프롬프트 커스터마이징
- Gradio로 웹 UI 입히기

---

## 🔑 핵심 코드 패턴

```python
# 기본 패턴
response = client.chat.completions.create(
    model="gpt-4o",
    messages=[
        {"role": "system", "content": "역할 설정"},
        {"role": "user", "content": "사용자 질문"}
    ]
)
answer = response.choices[0].message.content
```

```python
# 대화 유지 패턴
history = [{"role": "system", "content": "역할"}]
while True:
    user_input = input("You: ")
    history.append({"role": "user", "content": user_input})
    response = client.chat.completions.create(model="gpt-4o", messages=history)
    reply = response.choices[0].message.content
    history.append({"role": "assistant", "content": reply})
    print(f"AI: {reply}")
```
