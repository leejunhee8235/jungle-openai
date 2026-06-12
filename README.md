# Jungle AI Quiz Community Platform

정글 테마의 AI 퀴즈 커뮤니티 MVP입니다. 프론트엔드는 React + TypeScript + Vite + Tailwind CSS, 백엔드는 FastAPI + SQLAlchemy + Alembic으로 구성되어 있습니다.

## 빠른 시작

1. Python 3.11 이상과 Node.js 20 이상을 준비합니다.
2. 백엔드 의존성을 설치합니다.

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

3. 프론트엔드와 루트 의존성을 설치합니다.

```bash
npm install
npm --prefix frontend install
```

4. 환경 파일을 준비합니다.

```bash
copy .env.example backend\.env
```

5. DB를 만들고 데모 데이터를 넣습니다.

```bash
cd backend
alembic upgrade head
python -m app.seed
```

6. 루트에서 개발 서버를 실행합니다.

```bash
npm run dev
```

## 데모 계정

- 관리자: `admin@example.com` / `password`
- 일반 사용자: `demo@example.com` / `password`

## 데이터베이스

기본값은 SQLite입니다.

```env
DATABASE_URL=sqlite:///./jungle.db
ADMIN_EMAILS=["admin@example.com"]
```

PostgreSQL로 전환하려면 Docker를 실행한 뒤 `backend/.env`의 `DATABASE_URL`을 바꿉니다.

```bash
docker compose up -d postgres
```

```env
DATABASE_URL=postgresql+psycopg://jungle:jungle@localhost:5432/jungle
```

모델과 쿼리는 PostgreSQL 전환을 고려해 SQLite 전용 기능에 의존하지 않도록 구성했습니다. 벡터 검색은 현재 Python cosine similarity 계층으로 분리되어 있으며, 이후 pgvector로 교체할 수 있습니다.

## AI 설정

AI 엔드포인트는 `OPENAI_API_KEY`가 비어 있으면 명확한 설정 오류를 반환합니다. Agents SDK 구현은 공식 Agents SDK의 `Agent`, `Runner.run`, `output_type` 패턴에 맞춰 분리되어 있고, 출력은 Pydantic typed output으로 검증합니다.

## 주요 스크립트

- `npm run dev`: 프론트엔드와 백엔드 동시 실행
- `npm run dev:frontend`: Vite 개발 서버
- `npm run dev:backend`: FastAPI 개발 서버
- `npm run test`: 백엔드 pytest와 프론트엔드 Vitest 실행
- `npm run lint`: 프론트엔드 lint
- `npm run typecheck`: 프론트엔드 타입 검사

## 수동 검증 체크리스트

- 회원가입, 로그인, 현재 사용자 조회
- 일반 사용자 퀴즈 생성/수정/삭제와 타인 퀴즈 수정 차단
- 퀴즈 검색/필터, 상세, 풀이 제출, 결과 조회
- 즐겨찾기 추가/삭제/목록
- 관리자 페이지의 신고 확인, 퀴즈 비공개/삭제 처리
- AI 초안/수정/검수/튜터/추천 API의 API key 오류와 mock 테스트
- 문서 업로드, 청킹, 검색 계층, 문서 기반 생성 API
- 데스크톱/모바일에서 카드와 히어로 영역 줄바꿈 확인
