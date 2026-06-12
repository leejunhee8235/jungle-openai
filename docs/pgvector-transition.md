# pgvector 전환 가이드

현재 RAG 검색 계층은 `backend/app/ai/tools/retrieval.py`의 `deterministic_embedding`, `cosine_similarity`와 `DocumentChunk.embedding` JSON 저장으로 분리되어 있다. MVP에서는 SQLite에서도 동작하도록 Python에서 유사도 검색을 수행한다.

## 전환 절차

1. PostgreSQL Docker service를 실행한다.
2. `DATABASE_URL`을 `postgresql+psycopg://jungle:jungle@localhost:5432/jungle`로 변경한다.
3. PostgreSQL에 `vector` extension을 활성화한다.
4. `DocumentChunk.embedding` 컬럼을 JSON에서 pgvector 타입으로 바꾸는 Alembic migration을 추가한다.
5. retrieval repository를 만들어 현재 Python 정렬 대신 DB의 vector distance 연산을 호출하게 교체한다.
6. 기존 API 계약은 유지하고, RAG mock 테스트는 repository 인터페이스 기준으로 유지한다.

## 유지할 경계

- 업로드와 텍스트 추출은 documents 계층에 둔다.
- 청킹과 embedding 생성은 AI tool 계층에 둔다.
- 검색 구현은 repository로 감싸서 SQLite JSON, PostgreSQL pgvector, 외부 vector store를 같은 API로 교체한다.
