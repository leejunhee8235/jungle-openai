# Jungle AI Quiz Community Platform 스펙

## 1. 개요

Jungle AI Quiz Community Platform은 사용자가 직접 퀴즈를 만들고, 풀고, 즐겨찾기하며, OpenAI 기반 AI 도움을 받아 퀴즈 생성/수정/검수/학습 지원까지 받을 수 있는 정글 테마의 모던한 퀴즈 커뮤니티 플랫폼이다.

초기 구현은 하나의 모노레포에서 프론트엔드와 백엔드를 함께 관리한다. 프론트엔드는 React + TypeScript + Vite + Tailwind CSS, 백엔드는 FastAPI + SQLAlchemy + Alembic을 사용한다. 데이터베이스는 SQLite로 시작하되 `DATABASE_URL`만 교체하면 PostgreSQL Docker DB로 쉽게 전환할 수 있게 설계한다.

UI 기본 언어는 영어이며, 프로젝트 문서와 개발 가이드는 사용자가 별도로 요청하지 않는 한 한국어로 작성한다.

## 2. 저장소와 기본 구조

- 저장소 루트: `C:\junhee\OPENAIpr`
- 대상 GitHub 저장소: `https://github.com/leejunhee8235/jungle-openai`
- 기본 브랜치: `main`
- 모노레포 구조:
  - `frontend/`: React + TypeScript + Vite 앱
  - `backend/`: FastAPI 앱
  - `docs/`: 스펙, 구현 계획, 운영 문서
  - `docker-compose.yml`: PostgreSQL 전환 및 로컬 인프라 준비
  - 루트 `package.json`: 공통 개발 스크립트 제공

## 3. 제품 목표

- 단순 게시판이 아니라 실제 서비스 가능한 AI 퀴즈 커뮤니티 플랫폼을 만든다.
- 첫 화면부터 퀴즈 목록, 검색/필터, 퀴즈 생성, AI 생성 동선이 명확히 보여야 한다.
- 사용자는 직접 퀴즈를 만들거나 AI로 초안을 만들고, AI 검수 후 최종 확인해 등록할 수 있다.
- 관리자는 커뮤니티 품질과 운영 상태를 관리할 수 있다.
- AI tool 계층은 향후 MCP 서버로 공개할 수 있도록 분리한다.

## 4. 프론트엔드 스펙

### 4.1 기술 스택

- Vite
- React
- TypeScript
- React Router
- TanStack Query
- React Hook Form
- Zod
- Tailwind CSS
- lucide-react
- Vitest

### 4.2 주요 화면

- Home / Quiz Feed
  - 퀴즈 목록
  - 검색과 필터
  - `Create Quiz`, `Generate with AI` 진입 버튼
  - 반응형 히어로 영역
- Login / Register
  - JWT 기반 로그인
  - 회원가입 시 정글 테마 프로필 이미지 무작위 배정
- Quiz Detail
  - 퀴즈 정보, 작성자 프로필 이미지, 난이도, 태그, 통계
  - 즐겨찾기
  - 풀이 시작
- Solve Quiz
  - 객관식/주관식 풀이
  - 진행률 표시
- Result
  - 점수, 정답/오답, 해설
  - TutorAgent 기반 추가 학습 도움
- Create/Edit Quiz
  - 수동 퀴즈 작성/수정
  - 문제, 보기, 정답, 해설 입력
- AI Quiz Studio
  - 주제, 난이도, 문제 수, 문제 유형 입력
  - AI 초안 생성
  - AI 검수 결과 확인
  - 사용자 최종 확인 후 등록
- My Quizzes
  - 본인이 만든 퀴즈 목록
  - 수정/삭제/상태 확인
- Favorites
  - 즐겨찾기한 퀴즈 목록
- Profile
  - 기본 프로필 정보
  - 관심사와 풀이 이력 요약
- Admin Dashboard
  - 유저 관리
  - 퀴즈 관리
  - 신고/검수 대기 퀴즈 관리
  - 전체 통계
  - 사이트 개선 요청 작성

### 4.3 UI/UX 방향

- 흰색과 초록색을 중심으로 한 프리미엄 정글 테마
- 유치한 게임풍 표현 대신 미니멀하고 부드러운 웹앱 스타일
- 카드 반경은 기본적으로 8px 이하
- 과도한 장식, 오브, 단색 위주 팔레트, 과한 그라디언트는 피한다.
- 퀴즈 카드 대표 이미지는 별도 퀴즈 이미지가 아니라 작성자 프로필 이미지로 표시한다.
- 프로필 이미지는 잎, 나무, 열대 식물, 자연 오브젝트를 고급 제품 사진처럼 촬영한 느낌의 번들 이미지를 사용한다.

## 5. 백엔드 스펙

### 5.1 기술 스택

- FastAPI
- SQLAlchemy 2.x
- Alembic
- Pydantic Settings
- JWT 인증 라이브러리
- passlib 또는 bcrypt 기반 비밀번호 해싱
- OpenAI Python SDK
- OpenAI Agents SDK
- pypdf
- pytest

### 5.2 모듈 구조

- `auth`: 회원가입, 로그인, JWT, 현재 사용자
- `users`: 사용자 정보와 내 퀴즈
- `quizzes`: 퀴즈 CRUD, 목록, 검색/필터, 상세
- `attempts`: 풀이, 제출, 결과, 채점
- `favorites`: 즐겨찾기
- `reports`: 신고
- `admin`: 관리자 기능
- `ai`: AI agent orchestration과 API
- `documents`: 문서 업로드와 RAG
- `recommendations`: 추천

### 5.3 데이터 모델

- `User`
  - 이메일, 이름, 해시된 비밀번호, 역할, 프로필 이미지, 관심사, 생성일
- `Quiz`
  - 제목, 설명, 카테고리, 난이도, 문제 유형, 공개 상태, AI 생성 여부, 작성자, 통계
- `QuizQuestion`
  - 문제 본문, 유형, 정답, 해설, 순서
- `QuizOption`
  - 객관식 보기, 정답 여부, 순서
- `QuizAttempt`
  - 사용자, 퀴즈, 점수, 제출 시간
- `QuizAnswer`
  - 제출 답안, 정답 여부, 피드백
- `FavoriteQuiz`
  - 사용자와 퀴즈 매핑
- `QuizReport`
  - 신고 사유, 신고자, 상태
- `ReviewQueueItem`
  - AI 검수 또는 관리자 검수 대기 항목
- `Document`
  - 업로드 문서 메타데이터, 소유자, 상태
- `DocumentChunk`
  - 청크 텍스트, 임베딩 JSON, 출처 페이지/위치
- `AIJob`
  - AI 요청 유형, 상태, 입력, 출력, 오류
- `AdminImprovementRequest`
  - 자연어 요청, 정리된 이슈 제목/본문/우선순위/작업 범위

### 5.4 인증과 권한

- JWT access token 기반 인증
- 최소 역할:
  - `user`
  - `admin`
- 주요 의존성:
  - `get_current_user`
  - `require_admin`
  - `require_owner_or_admin`
- 일반 사용자는 본인 퀴즈만 수정/삭제할 수 있다.
- 관리자는 모든 유저/퀴즈/신고/검수 항목에 접근할 수 있다.

## 6. API 스펙

### 6.1 Auth

- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`

### 6.2 Quizzes

- `GET /quizzes`
- `POST /quizzes`
- `GET /quizzes/{quiz_id}`
- `PATCH /quizzes/{quiz_id}`
- `DELETE /quizzes/{quiz_id}`
- `POST /quizzes/{quiz_id}/publish`
- `GET /quizzes/{quiz_id}/solve`
- `POST /quizzes/{quiz_id}/submit`
- `GET /attempts/{attempt_id}/result`

### 6.3 Collections

- `GET /users/me/quizzes`
- `GET /favorites`
- `POST /favorites/{quiz_id}`
- `DELETE /favorites/{quiz_id}`

### 6.4 AI

- `POST /ai/quizzes/draft`
- `POST /ai/quizzes/{quiz_id}/edit`
- `POST /ai/quizzes/review`
- `POST /ai/tutor/explain`
- `GET /ai/recommendations`
- `POST /ai/quizzes/from-document`

### 6.5 Documents / RAG

- `POST /documents`
- `GET /documents`
- `GET /documents/{document_id}`

### 6.6 Admin

- `GET /admin/stats`
- `GET /admin/users`
- `PATCH /admin/users/{user_id}`
- `GET /admin/quizzes`
- `PATCH /admin/quizzes/{quiz_id}`
- `GET /admin/reports`
- `PATCH /admin/reports/{report_id}`
- `GET /admin/review-queue`
- `PATCH /admin/review-queue/{item_id}`
- `POST /admin/improvement-requests`

## 7. AI 아키텍처

### 7.1 기준

OpenAI Agents SDK를 기반으로 내부 agent 계층을 구현한다. 공식 Agents SDK 가이드를 1차 기준으로 사용한다.

참고 문서:

- https://developers.openai.com/api/docs/guides/agents
- https://developers.openai.com/api/docs/guides/agents/define-agents
- https://developers.openai.com/api/docs/guides/agents/guardrails-approvals
- https://developers.openai.com/api/docs/guides/embeddings

### 7.2 Agents

- `QuizCreatorAgent`
  - 주제, 난이도, 문제 수, 문제 유형을 받아 퀴즈 초안을 생성한다.
- `QuizEditorAgent`
  - 기존 퀴즈를 더 자연스럽고 명확하게 수정한다.
- `QuizReviewAgent`
  - 정답 오류, 해설 품질, 중복 여부, 부적절한 내용을 검수한다.
- `TutorAgent`
  - 사용자가 푼 문제에 대해 해설과 추가 학습 도움을 제공한다.
- `RecommendationAgent`
  - 사용자 관심사와 풀이 이력을 바탕으로 퀴즈를 추천한다.

### 7.3 내부 Tools

내부 tool은 `backend/app/ai/tools/`에 분리한다.

- 퀴즈 검색
- 중복 검사
- 정책/부적절 콘텐츠 검사
- 문서 검색
- 사용자 관심사 요약
- GitHub Issue spec formatter

MVP에서는 MCP를 필수로 붙이지 않지만, tool 함수는 타입이 명확하고 side effect가 분리된 구조로 작성해 향후 MCP 서버로 공개할 수 있게 한다.

### 7.4 AI 검수와 게시 흐름

1. 사용자가 AI 생성 조건을 입력한다.
2. `QuizCreatorAgent`가 퀴즈 초안을 생성한다.
3. `QuizReviewAgent`가 정답, 해설, 중복, 부적절성을 검수한다.
4. 검수 결과와 초안을 사용자에게 보여준다.
5. 사용자가 최종 확인하면 퀴즈가 등록되거나 공개된다.

## 8. RAG 스펙

- MVP는 `.txt`와 PDF 업로드를 지원한다.
- 업로드 문서에서 텍스트를 추출한다.
- 텍스트를 청크로 나눈다.
- 임베딩을 생성해 SQLite에는 JSON 형태로 저장한다.
- 검색은 Python cosine similarity로 구현한다.
- 향후 PostgreSQL `pgvector` 또는 외부 vector store로 전환할 수 있도록 retrieval 계층을 분리한다.
- 문서 기반 AI 퀴즈와 해설에는 참고 근거 chunk 정보를 포함한다.

## 9. 관리자 개선 요청 기능

관리자는 자연어로 사이트 개선 요청을 입력할 수 있다. 예: "Make quiz search filters more granular."

시스템은 이를 GitHub Issue로 옮길 수 있는 spec 문서 형태로 정리한다.

포함 항목:

- 이슈 제목
- 설명
- 우선순위
- 예상 작업 범위
- 필요한 화면 변경
- 필요한 API 변경
- 수락 기준

MVP에서는 실제 GitHub Issue 생성까지 필수로 하지 않고, issue-ready spec payload를 저장한다.

## 10. 환경 변수

- `DATABASE_URL`
- `SECRET_KEY`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `OPENAI_API_KEY`
- `OPENAI_AGENT_MODEL`
- `OPENAI_EMBEDDING_MODEL`
- `CORS_ORIGINS`

기본 임베딩 모델은 `text-embedding-3-small`로 시작한다.

## 11. 테스트 범위

### 백엔드

- 회원가입, 로그인, JWT 인증
- Role 기반 권한
- 퀴즈 CRUD와 소유권 검사
- 검색과 필터
- 즐겨찾기 추가/삭제/목록
- 풀이 제출과 채점
- AI endpoint mock
- RAG 청킹/검색 mock
- 관리자 통계와 moderation 권한

### 프론트엔드

- 인증 흐름
- 보호 라우트
- 퀴즈 피드 필터
- 생성/수정 폼
- 풀이/결과 화면
- 즐겨찾기
- 관리자 탭

### 수동 검증

- 백엔드와 프론트엔드를 로컬에서 실행한다.
- seed data를 생성한다.
- 일반 사용자와 관리자로 로그인한다.
- 수동 퀴즈 생성, AI 초안 생성, 검수, 공개, 문서 업로드, 문서 기반 생성, 풀이 제출, 추천 조회를 확인한다.
- 모바일/데스크톱 반응형을 확인한다.

## 12. MVP 가정

- AI 기능은 `OPENAI_API_KEY`가 있어야 동작한다.
- API 키가 없으면 AI endpoint는 명확한 설정 오류를 반환하고, 나머지 앱 기능은 정상 동작한다.
- 프로필 이미지는 사용자가 업로드하지 않고 번들 asset 중 무작위 배정한다.
- GitHub Issue 생성은 MVP에서 optional이며, 우선 issue-ready spec 저장을 구현한다.
- 로컬 개발자는 Python 3.11 이상을 설치해 `backend/.venv`를 만든다.
