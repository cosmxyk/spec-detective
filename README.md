# Spec Detective

현업의 모호하거나 불완전한 요구사항을 분석해 구조화된 개발 명세서로 정리하는 AI 기반 웹 애플리케이션입니다. 현재 Phase 1은 Next.js 프론트엔드와 FastAPI 백엔드의 기본 실행 구성, Health Check, 테스트를 제공합니다.

## 기술 구성

- Frontend: Next.js App Router, React, TypeScript, Tailwind CSS, npm
- Backend: Python, FastAPI, Pydantic
- 테스트: Pytest, Playwright

## 로컬 실행

루트 `.env.example`에는 로컬 연결값과 이후 Phase에서 사용할 비어 있는 환경변수 항목이 있습니다. 비밀값을 넣지 않은 예제이므로 로컬 실행 시 루트 `.env`와 Frontend의 `frontend/.env.local`에 복사해서 사용할 수 있습니다.

루트에서 Backend 환경 파일을 준비합니다:

```powershell
Copy-Item .env.example .env
```

Backend 터미널:

```powershell
cd backend
python -m pip install -e ".[dev]"
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001 --env-file ..\.env
```

Frontend 터미널:

```powershell
cd frontend
npm ci
Copy-Item ..\.env.example .env.local
npm run dev -- --hostname 127.0.0.1 --port 3001
```

브라우저에서 `http://localhost:3001`을 열면 Backend 연결 상태를 볼 수 있습니다. Health Check API는 `GET http://localhost:8001/api/v1/health`입니다.

## 테스트

Backend:

```powershell
cd backend
python -m pytest -v
```

Frontend E2E (Playwright가 Backend와 Frontend 개발 서버를 자동으로 시작합니다):

```powershell
cd frontend
npx playwright install chromium
npm run test:e2e
```

Frontend 정적 검사 및 빌드:

```powershell
cd frontend
npm run lint
npm run build
```

추가 설계 기준과 MVP 범위는 [`docs`](docs/) 아래 문서를 참고하세요.
