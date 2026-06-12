# Jungle AI Quiz Community Platform 구현 계획

## 우선순위 기준

- P0: 프로젝트가 실행되고 핵심 사용자 흐름을 검증하는 데 반드시 필요
- P1: MVP 완성도와 서비스 가능성을 높이는 핵심 기능
- P2: 운영/확장/품질을 위한 고도화 기능

## 마일스톤 0: 저장소와 개발 환경 기반 구축 (P0)

목표: 프론트엔드와 백엔드를 함께 개발할 수 있는 모노레포 기반을 만든다.

작업:

- Git 저장소를 초기화하고 기본 브랜치를 `main`으로 설정한다.
- GitHub remote를 `https://github.com/leejunhee8235/jungle-openai.git`로 설정한다.
- 루트에 `package.json`을 만들고 공통 스크립트를 제공한다.
  - `npm run dev`
  - `npm run dev:frontend`
  - `npm run dev:backend`
  - `npm run test`
- `frontend/` Vite React TypeScript 프로젝트를 구성한다.
- `backend/` FastAPI 프로젝트를 구성한다.
- `.gitignore`, `.env.example`, `README.md`, `docker-compose.yml`을 작성한다.
- PostgreSQL Docker service를 준비하되 기본 실행은 SQLite로 둔다.

완료 기준:

- 루트에서 프론트엔드와 백엔드 개발 서버를 각각 실행할 수 있다.
- README만 보고 로컬 개발 환경을 구성할 수 있다.
- SQLite 기본값과 PostgreSQL 전환 방법이 문서화되어 있다.

## 마일스톤 1: 백엔드 핵심 도메인과 인증 (P0)

목표: 퀴즈 커뮤니티의 서버 핵심 기능을 구현한다.

작업:

- FastAPI 앱 구조를 모듈별로 정리한다.
- Pydantic settings 기반 환경 설정을 만든다.
- SQLAlchemy 2.x 기반 DB 세션, Base, 모델을 만든다.
- Alembic 마이그레이션을 설정한다.
- `User`, `Quiz`, `QuizQuestion`, `QuizOption`, `QuizAttempt`, `QuizAnswer`, `FavoriteQuiz` 모델을 우선 구현한다.
- JWT 회원가입, 로그인, 현재 사용자 조회를 구현한다.
- `user`, `admin` role과 권한 dependency를 구현한다.
- 퀴즈 CRUD, 목록, 상세, 검색/필터 API를 구현한다.
- 풀이 제출과 결과 조회 API를 구현한다.
- 즐겨찾기 API를 구현한다.
- seed command로 admin, demo user, demo quiz, favorites, attempts를 생성한다.

완료 기준:

- 일반 사용자는 본인 퀴즈를 생성/수정/삭제할 수 있다.
- 타인의 퀴즈 수정/삭제는 막힌다.
- 관리자는 모든 퀴즈에 접근할 수 있다.
- 퀴즈 풀이와 채점 결과가 저장된다.

## 마일스톤 2: 프론트엔드 핵심 사용자 경험 (P0)

목표: 사용자가 실제로 퀴즈를 탐색, 생성, 풀이, 즐겨찾기할 수 있는 화면을 만든다.

작업:

- Tailwind CSS와 전역 디자인 토큰을 설정한다.
- 흰색/초록색 기반의 프리미엄 정글 테마를 구현한다.
- 라우팅 구조를 만든다.
  - Home
  - Login
  - Register
  - Quiz Detail
  - Solve Quiz
  - Result
  - Create/Edit Quiz
  - My Quizzes
  - Favorites
  - Profile
- API client와 JWT token 저장/인증 context를 구현한다.
- TanStack Query로 목록/상세/즐겨찾기/내 퀴즈 데이터를 관리한다.
- React Hook Form과 Zod로 폼 검증을 구현한다.
- 퀴즈 카드에 작성자 프로필 이미지를 대표 이미지처럼 표시한다.
- 검색/필터 UI를 구현한다.
- 모바일과 데스크톱에서 히어로 영역 줄바꿈과 카드 레이아웃을 검증한다.

완료 기준:

- 첫 화면에서 퀴즈 목록, 필터, 생성 동선이 바로 보인다.
- 일반 사용자는 로그인 후 퀴즈를 만들고 풀고 즐겨찾기할 수 있다.
- UI 문구는 영어로 표시된다.
- 전체 스타일이 유치한 게임풍이 아니라 모던한 웹앱 느낌을 유지한다.

## 마일스톤 3: 관리자 기능과 운영 화면 (P1)

목표: 운영자가 커뮤니티 상태와 콘텐츠 품질을 관리할 수 있게 한다.

작업:

- 백엔드 모델을 확장한다.
  - `QuizReport`
  - `ReviewQueueItem`
  - `AdminImprovementRequest`
- 관리자 API를 구현한다.
  - 통계
  - 유저 목록/수정
  - 퀴즈 목록/상태 변경
  - 신고 목록/처리
  - 검수 대기열
  - 개선 요청 저장
- Admin Dashboard를 구현한다.
- 관리자 화면은 탭 기반의 밀도 있는 운영 UI로 만든다.
- 개선 요청 입력을 issue-ready spec 형태로 변환해 저장한다.

완료 기준:

- admin role만 관리자 API와 화면에 접근할 수 있다.
- 관리자는 유저/퀴즈/신고/검수 항목을 확인하고 상태를 바꿀 수 있다.
- 자연어 개선 요청이 제목, 설명, 우선순위, 작업 범위, 화면/API 변경, 수락 기준으로 정리된다.

## 마일스톤 4: AI Agents MVP (P1)

목표: OpenAI Agents SDK 기반으로 퀴즈 생성/수정/검수/튜터/추천의 초기 기능을 제공한다.

작업:

- `backend/app/ai/agents/`와 `backend/app/ai/tools/` 구조를 만든다.
- AI 설정을 환경 변수화한다.
  - `OPENAI_API_KEY`
  - `OPENAI_AGENT_MODEL`
  - `OPENAI_EMBEDDING_MODEL`
- Pydantic typed output을 정의한다.
  - 퀴즈 초안
  - 퀴즈 수정안
  - 검수 결과
  - 튜터 해설
  - 추천 결과
- `QuizCreatorAgent`를 구현한다.
- `QuizEditorAgent`를 구현한다.
- `QuizReviewAgent`를 구현한다.
- `TutorAgent`를 구현한다.
- `RecommendationAgent`를 구현한다.
- API key가 없을 때 명확한 설정 오류를 반환한다.
- AI Quiz Studio 화면을 만든다.
- AI 생성 결과는 검수와 사용자 최종 확인 전에는 공개하지 않는다.

완료 기준:

- 사용자는 조건을 입력해 AI 퀴즈 초안을 생성할 수 있다.
- AI 검수 결과를 보고 최종 등록할 수 있다.
- 기존 퀴즈를 AI로 개선할 수 있다.
- 풀이 결과 화면에서 AI 튜터 도움을 받을 수 있다.
- 추천 API가 사용자 관심사/풀이 이력 기반 결과를 반환한다.

## 마일스톤 5: RAG 문서 기반 생성 (P1)

목표: 사용자가 업로드한 자료를 근거로 AI 퀴즈와 해설을 만들 수 있게 한다.

작업:

- `Document`, `DocumentChunk` 모델을 구현한다.
- `.txt` 업로드를 구현한다.
- PDF 업로드와 텍스트 추출을 구현한다.
- 텍스트 청킹 로직을 만든다.
- OpenAI embedding 생성 로직을 만든다.
- SQLite에는 embedding을 JSON으로 저장한다.
- Python cosine similarity 검색을 구현한다.
- document retrieval tool을 AI tool 계층에 연결한다.
- 문서 기반 퀴즈 생성 API와 화면을 구현한다.
- 해설에 참고 chunk 정보를 포함한다.
- pgvector 전환 가이드를 문서화한다.

완료 기준:

- 사용자는 텍스트 또는 PDF 자료를 업로드할 수 있다.
- 업로드 문서 기반으로 AI 퀴즈 초안을 만들 수 있다.
- 생성된 해설에는 근거 자료 정보가 포함된다.
- retrieval 계층은 향후 pgvector로 교체 가능하게 분리되어 있다.

## 마일스톤 6: 테스트와 품질 보강 (P1)

목표: MVP 핵심 기능의 회귀를 막고 안정적으로 개발을 이어갈 수 있게 한다.

작업:

- 백엔드 pytest 환경을 구성한다.
- 인증/권한 테스트를 작성한다.
- 퀴즈 CRUD와 소유권 테스트를 작성한다.
- 검색/필터 테스트를 작성한다.
- 즐겨찾기 테스트를 작성한다.
- 풀이/채점 테스트를 작성한다.
- AI endpoint는 Agents SDK 호출을 mock 처리해 테스트한다.
- RAG는 embedding 생성과 retrieval을 mock 처리해 테스트한다.
- 관리자 권한과 통계 테스트를 작성한다.
- 프론트엔드 Vitest 환경을 구성한다.
- 인증 흐름, 보호 라우트, 필터, 폼, 즐겨찾기, 관리자 탭 테스트를 작성한다.

완료 기준:

- `npm run test`로 주요 테스트를 실행할 수 있다.
- AI API key 없이도 mock 기반 테스트가 통과한다.
- 핵심 권한 정책이 테스트로 보호된다.

## 마일스톤 7: 통합 검증과 배포 준비 (P2)

목표: GitHub 저장소에 올릴 수 있는 완성도와 운영 준비도를 갖춘다.

작업:

- 전체 README를 한국어로 정리한다.
- `.env.example`을 최신 상태로 유지한다.
- seed data와 demo 계정을 문서화한다.
- 로컬 수동 검증 체크리스트를 작성한다.
- `docker-compose.yml`로 PostgreSQL 실행을 검증한다.
- SQLite에서 PostgreSQL로 전환하는 절차를 검증한다.
- 프론트엔드 반응형 레이아웃을 데스크톱/모바일에서 확인한다.
- 코드 포맷, lint, typecheck 스크립트를 정리한다.
- GitHub push 전 불필요한 파일과 secret이 없는지 확인한다.

완료 기준:

- 새 개발자가 README만 보고 실행할 수 있다.
- SQLite와 PostgreSQL 설정이 모두 문서화되어 있다.
- 데모 계정으로 주요 사용자/관리자 흐름을 확인할 수 있다.
- GitHub 저장소에 올릴 준비가 되어 있다.

## 구현 순서 요약

1. P0 저장소/환경
2. P0 백엔드 인증/퀴즈/풀이/즐겨찾기
3. P0 프론트엔드 핵심 화면
4. P1 관리자 기능
5. P1 AI Agents MVP
6. P1 RAG 문서 기반 생성
7. P1 테스트 보강
8. P2 통합 검증과 배포 준비
