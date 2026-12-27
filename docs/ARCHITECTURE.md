# ARCHITECTURE — Spec Detective

- 문서 버전: 1.0
- 상태: Draft

## 1. 아키텍처 원칙
Modular Monolith를 사용한다. 초기 MVP에서 마이크로서비스를 도입하지 않는다. Frontend와 Backend는 배포 단위로 분리하되 Backend 내부는 도메인 모듈로 구분한다.

## 2. 시스템 구성
```mermaid
flowchart TD
    U[Business / Developer] --> FE[Next.js Frontend]
    FE --> API[FastAPI Backend]
    API --> WS[Workspace Module]
    API --> REQ[Requirement Module]
    API --> FILE[File Module]
    API --> AI[Analysis Module]
    API --> SPEC[Specification Module]
    API --> COL[Collaboration / Approval]
    WS --> DB[(Neon PostgreSQL)]
    REQ --> DB
    AI --> DB
    SPEC --> DB
    COL --> DB
    FILE --> OBJ[Object Storage]
    AI --> OAI[OpenAI API]
```

## 3. 기술 구성
### Frontend
- Next.js App Router, React, TypeScript, Tailwind CSS.
- 화면 렌더링, 입력 수집, API 호출, 사용자 상태 표시 담당.

### Backend
- Python, FastAPI, Pydantic, SQLAlchemy, Alembic.
- API, 비즈니스 규칙, 권한, AI 호출, 데이터 저장 담당.

### AI
- OpenAI API 및 Structured Outputs.
- Pydantic으로 응답 검증 후 저장.
- 모델명과 프롬프트 버전 기록.

### Database
- Neon PostgreSQL.
- 관계형 핵심 데이터 및 JSONB 기반 분석/명세서 본문 저장.
- MVP에서 pgvector는 필수로 사용하지 않는다.

### File Storage
- Object Storage에 원본 저장.
- DB에는 storage_key와 메타데이터 저장.
- 실제 제공자는 구현 전 확정한다. 후보: Vercel Blob 또는 S3 호환 스토리지.

## 4. Backend 구조
```text
backend/
├── app/
│   ├── main.py
│   ├── core/
│   ├── api/
│   ├── modules/
│   │   ├── workspace/
│   │   ├── project/
│   │   ├── requirement/
│   │   ├── file/
│   │   ├── analysis/
│   │   ├── specification/
│   │   ├── collaboration/
│   │   └── approval/
│   ├── schemas/
│   ├── services/
│   └── models/
├── migrations/
├── tests/
└── pyproject.toml
```

각 도메인 모듈은 필요한 경우 `router.py`, `service.py`, `repository.py`, `schemas.py`로 나눈다.

## 5. Frontend 구조
```text
frontend/
├── app/
├── components/
│   ├── layout/
│   ├── requirement/
│   ├── analysis/
│   ├── specification/
│   └── review/
├── lib/
├── hooks/
├── types/
└── public/
```

## 6. AI 분석 파이프라인
1. 요구사항 버전 및 첨부 자료 조회
2. 파일 추출 완료 여부 확인
3. 입력 텍스트 정규화
4. 분석 컨텍스트 구성
5. OpenAI API 호출
6. Structured Output 수신
7. Pydantic 검증
8. Finding 및 근거 검증
9. 트랜잭션으로 결과 저장
10. 사용자에게 분석 결과 제공

AI 출력이 검증되지 않으면 정상 결과로 저장하지 않는다. 실패 상태와 오류 정보를 기록한다.

## 7. 비동기 처리
분석 요청은 `202 Accepted`로 접수하고 상태 조회 API를 제공한다. 초기 개발에서는 FastAPI BackgroundTasks를 사용할 수 있으나, 프로세스 재시작 시 작업 유실 위험을 문서화한다. 배포 환경의 안정성이 요구되면 영속 작업 큐로 전환한다. 작업 실행 인터페이스는 교체 가능하도록 분리한다.

## 8. 파일 처리
- 파일 검증
- Object Storage 저장
- DB 메타데이터 저장
- 텍스트 추출
- 추출 상태 기록
- 분석 컨텍스트에 포함

PDF: PyMuPDF, DOCX: python-docx, XLSX: openpyxl, PPTX: python-pptx. 이미지는 멀티모달 입력을 사용한다.

## 9. 보안 및 세션
- 세션 토큰은 안전한 난수로 생성하고 DB에는 해시 저장.
- HttpOnly/Secure Cookie 사용.
- Cross-site 쿠키가 필요한 경우 SameSite 및 CORS/CSRF 구성을 함께 검토.
- 모든 리소스 요청에서 workspace 소유권 확인.
- 데모 역할은 서버 세션에서 관리.
- 역할 전환은 데모 편의 기능이며 기업용 인증을 대체하지 않는다.

## 10. 배포
- Frontend: Vercel
- Backend: Python ASGI 호스팅 환경
- Database: Neon
- File Storage: Object Storage
- AI: OpenAI API
- Source: GitHub

Backend 호스팅 제공자와 배포 방식은 실제 FastAPI 실행, BackgroundTasks 지속성, 파일 처리 제한을 확인한 뒤 확정한다.

## 11. 환경변수
Backend:
`DATABASE_URL`, `OPENAI_API_KEY`, `SESSION_SECRET`, `CORS_ORIGINS`, `STORAGE_PROVIDER`, `STORAGE_BUCKET`, `STORAGE_ACCESS_KEY`, `STORAGE_SECRET_KEY`

Frontend:
`NEXT_PUBLIC_API_BASE_URL`

실제 비밀값은 Git에 커밋하지 않는다.
