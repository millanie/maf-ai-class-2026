# 🚀 고등학생 AI 교육 프로그램 2026

> **"미래세대가 만들어가는 AI 축제"** — Microsoft x 주강사 & 대학생 멘토 팀 프로젝트

## 📋 프로그램 개요

| 항목 | 내용 |
|------|------|
| **대상** | 고등학생 (프로그래밍 초보 ~ 중급) |
| **기간** | 2026년 5월 ~ 8월 (총 6회) |
| **실습 환경** | GitHub Codespaces + Jupyter Notebook |
| **기술 스택** | Python, Azure OpenAI, LangChain, Gradio, ChromaDB |

## 🗓️ 커리큘럼

| 회차 | 날짜 | 주제 | 숙제 |
|------|------|------|------|
| 4회차 | 5/16(토) | [AI 기초 이론](./session-04-ai-basics/) | 프롬프트 마스터 챌린지 |
| 5회차 | 5/30(토) | [AI 프로그래밍 실습](./session-05-programming/) | 나만의 AI 챗봇 만들기 |
| 6회차 | 7/11(토) | [AI 에이전트 개발 1](./session-06-agent-v1/) | 꼬맨틀(Semantle) 클론 |
| 7회차 | 7/18(토) | [AI 에이전트 개발 2](./session-07-agent-v2/) | AI 학교 생활 도우미 |
| 8회차 | 8/8(토) | [해커톤](./session-08-hackathon/) | - |
| 9회차 | 8/22(토) | [파인콘 AI 축제](./session-09-pine-con/) | - |

## ⚡ 빠른 시작

### 1. Codespace 열기

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new)

또는 이 레포에서 `Code` → `Codespaces` → `Create codespace on main` 클릭

### 2. 환경 변수 설정

```bash
cp .env.example .env
```

`.env` 파일을 열고 수업 시간에 공유받은 API 키를 입력하세요:

```
AZURE_OPENAI_KEY=여기에_키_입력
AZURE_OPENAI_ENDPOINT=여기에_엔드포인트_입력
AZURE_OPENAI_DEPLOYMENT=gpt-4o
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-ada-002
```

### 3. 패키지 설치

```bash
uv sync
```

### 4. 실습 시작

각 회차 폴더의 `practice/` 디렉토리에서 Jupyter Notebook을 열어 실습을 진행하세요.

## 📁 폴더 구조

```
ai-class-2026/
├── .devcontainer/          # Codespace 환경 설정
├── session-04-ai-basics/   # 4회차: AI 기초 이론
│   ├── lecture/            #   강의 노트
│   ├── practice/           #   실습 노트북
│   └── homework/           #   숙제
├── session-05-programming/ # 5회차: AI 프로그래밍
├── session-06-agent-v1/    # 6회차: 에이전트 개발 1
├── session-07-agent-v2/    # 7회차: 에이전트 개발 2
├── session-08-hackathon/   # 8회차: 해커톤
├── session-09-pine-con/    # 9회차: AI 축제
└── utils/                  # 공통 유틸리티
```

## ⚠️ 주의사항

- 🔑 **API 키 보안**: `.env` 파일은 절대 커밋하지 마세요 (`.gitignore`에 포함됨)
- 💰 **비용 관리**: API 호출 시 `max_tokens`를 적절히 설정하세요
- 🤖 **AI 윤리**: AI의 편향, 할루시네이션, 저작권 문제를 항상 인식하세요
- 🔒 **개인정보**: 개인정보를 AI에 입력하지 마세요

## 📚 참고 자료

- [Azure OpenAI 공식 문서](https://learn.microsoft.com/azure/ai-services/openai/)
- [LangChain 한국어 튜토리얼](https://wikidocs.net/book/14314)
- [Prompt Engineering Guide (한국어)](https://www.promptingguide.ai/kr)
- [Gradio 공식 문서](https://www.gradio.app/docs)
