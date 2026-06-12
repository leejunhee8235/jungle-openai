# 수동 검증 체크리스트

## 계정과 권한

- `admin@example.com` / `password`로 로그인해 Admin Dashboard에 접근한다.
- `demo@example.com` / `password`로 로그인해 Admin Dashboard 접근이 차단되는지 확인한다.
- 일반 사용자가 본인 퀴즈만 수정/삭제할 수 있는지 확인한다.

## 핵심 사용자 흐름

- Home에서 검색어와 난이도 필터를 적용한다.
- Create Quiz에서 퀴즈를 만들고 상세 화면으로 이동한다.
- 퀴즈를 풀고 Result 화면에서 점수와 해설을 확인한다.
- Favorite 저장 후 Favorites 화면에 표시되는지 확인한다.

## AI와 RAG

- `OPENAI_API_KEY`가 없을 때 AI Studio가 명확한 설정 오류를 보여주는지 확인한다.
- `.txt` 문서를 업로드하고 chunks가 생성되는지 확인한다.
- API key를 설정한 뒤 AI draft, review, tutor, recommendation, from-document 흐름을 확인한다.

## 반응형 UI

- 390px 모바일 폭에서 히어로 텍스트와 버튼이 겹치지 않는지 확인한다.
- 1440px 데스크톱 폭에서 퀴즈 카드 그리드와 관리자 탭이 안정적으로 보이는지 확인한다.
