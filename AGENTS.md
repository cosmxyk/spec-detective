# AGENTS.md

# Spec Detective — AI 기반 요구사항 분석 플랫폼

## 1. 프로젝트 개요
Spec Detective는 현업 담당자가 작성한 모호하거나 불완전한 요구사항을 AI로 분석하고, 개발자가 이해하고 구현할 수 있는 구조화된 개발 명세서로 변환하는 웹 애플리케이션이다.

핵심 목표는 실제 동작하는 포트폴리오 MVP를 완성하는 것이다. 불필요한 기능을 추가하지 않는다.

### 주요 사용자
- BUSINESS: 요구사항 작성, 분석 검토, 질문 답변, 댓글, 명세서 승인
- DEVELOPER: 분석 및 명세서 검토, 댓글, 승인/반려
- DEMO USER: 회원가입 없이 데모 세션을 생성하고 역할을 전환하는 사용자

## 2. 개발 원칙

### 2.1 명세 주도 개발
기능 구현 전 관련 문서를 확인한다.
문서 우선순위:
1. PRD.md
2. FUNCTIONAL-SPEC.md
3. USER-FLOW.md
4. DATABASE.md
5. API-SPEC.md
6. ARCHITECTURE.md
7. TEST-PLAN.md
8. DESIGN-REVIEW.md

문서 충돌 시 DESIGN-REVIEW.md의 설계 결정을 우선하되, 충돌과 영향은 보고하고 관련 문서를 수정한다. 업무 규칙을 임의로 만들지 않는다.

### 2.2 작고 검증 가능한 변경
- 하나의 논리적 기능 단위로 구현한다.
- 기능 구현과 테스트를 함께 수행한다.
- 관련 테스트를 실제 실행한 후 결과를 보고한다.
- 변경 파일, 주요 결정, 제한사항을 간결하게 설명한다.

### 2.3 과도한 설계 방지
명시적 요청이 없는 한 마이크로서비스, 멀티 에이전트, 자체 모델 학습, SSO, 실시간 공동 편집, Jira/Slack 연동, 자동 코드 생성, 필수 RAG/벡터 DB를 추가하지 않는다.

## 3. 기술 스택
- Frontend: Next.js, React, TypeScript, App Router, Tailwind CSS
- Backend: Python, FastAPI, Pydantic, SQLAlchemy, Alembic
- AI: OpenAI API, Structured Outputs
- DB: Neon PostgreSQL
- File: PyMuPDF, python-docx, openpyxl, python-pptx, multimodal input
- Test: Pytest, Playwright
- Deploy: Vercel Frontend, Python 호스팅 Backend, Neon, Object Storage, GitHub

기술 스택 변경은 영향과 이유를 설명하고 중요한 변경은 승인받는다.

## 4. 아키텍처
Modular Monolith를 사용한다. Frontend와 Backend는 분리하되 Backend 내부는 도메인 모듈로 구성한다.

### Backend 기준 구조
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

필요한 모듈은 `router.py`, `service.py`, `repository.py`, `schemas.py`로 책임을 분리한다. 불필요한 추상화는 피한다.

### Frontend 기준 구조
```text
frontend/
├── app/
├── components/
├── lib/
├── hooks/
├── types/
└── public/
```

## 5. 코딩 규칙
### Python
- PEP 8, Type Hint 사용
- Pydantic으로 API 검증
- SQLAlchemy로 DB 접근
- 비즈니스 로직을 Router에 두지 않음
- 예외를 명시적으로 처리

### TypeScript
- strict mode
- 불필요한 `any` 금지
- API 타입 명시
- API 호출과 UI 책임 분리
- loading/empty/error 상태 처리

### 공통
- 비밀정보 하드코딩 금지
- 중복 로직 및 dead code 방지
- 오류를 조용히 무시하지 않음
- Mock은 개발용임을 명확히 표시하고 격리

## 6. 데이터베이스
핵심 테이블:
`workspaces`, `projects`, `requirements`, `requirement_versions`, `source_files`, `analyses`, `analysis_findings`, `clarification_questions`, `specifications`, `comments`, `approval_records`.

Alembic으로 모든 스키마 변경을 관리한다. 요구사항과 명세서 버전은 불변 데이터로 보존한다. 과거 데이터를 임의 삭제하거나 덮어쓰지 않는다.

## 7. Workspace 및 권한
- 데모 세션 생성 시 독립 Workspace를 생성한다.
- 세션 토큰은 안전한 난수로 생성하고 DB에는 해시만 저장한다.
- 배포 환경에서 HttpOnly/Secure Cookie를 사용한다.
- 모든 리소스 접근 시 Workspace 소유권을 서버에서 확인한다.
- 역할은 `BUSINESS`, `DEVELOPER`.
- 서버 세션의 `current_role`을 권한 근거로 사용한다.
- 클라이언트 전달 role을 신뢰하지 않는다.

## 8. API
- Base Path: `/api/v1`
- REST 방식, UUID, JSON, UTC ISO 8601
- Pydantic 검증 및 공통 오류 응답 사용
- API 변경 시 API-SPEC.md와 관련 테스트를 함께 수정

## 9. AI 개발
Finding Type:
`MISSING`, `AMBIGUOUS`, `CONFLICT`, `ASSUMPTION`.

Severity:
`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`.

Review Status:
`OPEN`, `CONFIRMED`, `RESOLVED`, `REJECTED`.

AI는 원본 근거를 제공하고 불확실성을 표시한다. 미확인 업무 규칙을 확정하지 않는다. Structured Outputs를 사용하고 Pydantic 검증 후 DB에 저장한다. Prompt는 비즈니스 로직과 분리하고 버전을 기록한다.

AI 오류(Timeout, Rate Limit, Provider Error, 잘못된 출력, 빈 응답)를 처리하고 무한 재시도하지 않는다.

초기 평가 목표:
- 30개 사례
- Precision >= 0.85
- Recall >= 0.80
- F1 >= 0.82
- Evidence Validity >= 0.95

이는 목표값이지 보장 성능이 아니다.

## 10. 파일 처리
지원 형식: PDF, DOCX, XLSX, PPTX, PNG, JPG, JPEG, WEBP.
최대 크기: 파일당 20MB.

업로드 시 형식·크기·MIME 검증, 파일명 정규화, Object Storage 저장, 메타데이터 저장을 수행한다. 파일 URL을 공개하지 않는다. 필수 파일 추출 완료 전에는 AI 분석을 실행하지 않는다.

추출 상태: `PENDING`, `PROCESSING`, `COMPLETED`, `FAILED`.

## 11. 명세서 및 승인
명세서는 원본 요구사항, 분석 결과, 사용자 답변 및 참고자료를 기반으로 생성한다. 미해결 항목은 `open_questions`에 유지한다.

승인 역할은 BUSINESS와 DEVELOPER다. 동일 명세서 버전에서 양쪽 모두 승인해야 최종 승인된다. 반려 시 해당 버전은 REJECTED다. 새 버전은 재승인 대상이며 과거 승인 기록은 보존한다.

## 12. 테스트
Backend는 Pytest, Frontend E2E는 Playwright를 사용한다.
```bash
pytest -v
npx playwright test
```
AI 평가:
```bash
pytest tests/ai_evaluation -v
```
실제로 실행하지 않은 테스트를 통과했다고 보고하지 않는다. 외부 자격증명 등으로 실행할 수 없으면 제한을 명시한다.

## 13. 개발 순서
1. 프로젝트 기반 구성: Next.js, FastAPI, 환경변수, Health Check
2. Workspace 및 DB: 모델, Migration, 세션, 격리
3. 요구사항 관리: 프로젝트, 요구사항, 버전
4. 파일 처리: 업로드, 스토리지, 텍스트 추출
5. AI 분석: 스키마, Prompt, 분석, Finding, 질문
6. 명세서: 생성, 조회, 버전
7. 협업 및 승인: 댓글, 승인, 반려
8. 품질 및 배포: 테스트, AI 평가, 배포

각 Phase의 완료 조건은 관련 설계 문서를 따른다. 현재 요청된 Phase만 구현하고 미래 기능을 미리 구현하지 않는다.

## 14. Git 규칙
권장 Commit 형식:
```text
feat: add demo workspace creation
fix: prevent cross-workspace access
test: add approval workflow tests
refactor: separate analysis service
docs: update API specification
```
`.env`, API Key, 세션 토큰, DB 자격증명, 업로드 사용자 문서, 임시 파일 및 빌드 산출물을 커밋하지 않는다.

## 15. 환경변수
Backend:
`DATABASE_URL`, `OPENAI_API_KEY`, `SESSION_SECRET`, `CORS_ORIGINS`, `STORAGE_PROVIDER`, `STORAGE_BUCKET`, `STORAGE_ACCESS_KEY`, `STORAGE_SECRET_KEY`.

Frontend:
`NEXT_PUBLIC_API_BASE_URL`.

비밀정보는 서버에만 보관하고 `.env.example`에는 변수명만 기재한다.

## 16. Codex 작업 절차
1. AGENTS.md 및 관련 문서 확인
2. Repository와 기존 구현 확인
3. 중요한 변경은 작업 계획 및 영향 설명
4. 범위를 지켜 구현
5. 관련 테스트 실행
6. 구현 내용, 변경 파일, 테스트 결과, 제한사항, 다음 작업 보고

기존 사용자 작업을 덮어쓰지 않는다. 파괴적 DB 변경은 명시적 승인 없이 수행하지 않는다. 중요하지 않은 구현 선택은 합리적인 기본값을 사용한다.

## 17. 완료 정의
- 요청 기능 구현
- 아키텍처 및 명세 준수
- 입력 검증 및 오류 처리
- 관련 테스트 작성/수정 및 실행
- 알려진 치명적 회귀 없음
- 필요한 문서 갱신
- 제한사항 보고

UI나 API Endpoint가 존재하는 것만으로 기능 완료로 판단하지 않는다.

## 18. 제품 방향
이 프로젝트는 비즈니스 문제 이해, 요구사항 분석, AI의 실무 적용, 구조화된 데이터/API 설계, 실제 애플리케이션 구현, AI 품질 검증 및 배포 역량을 보여주는 포트폴리오다.

기술적 복잡성보다 제품 완성도, 신뢰성, 시연 가능한 가치를 우선한다.
