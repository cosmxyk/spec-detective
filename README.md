# Spec Detective 문서 패키지

이 패키지는 Spec Detective 포트폴리오 MVP의 기획·설계·개발 지침 초안입니다.

## 문서 목록
- `PRD.md`: 제품 요구사항 정의
- `FUNCTIONAL-SPEC.md`: 기능 상세 명세
- `USER-FLOW.md`: 사용자 흐름 및 화면 정의
- `DATABASE.md`: 데이터베이스 설계
- `API-SPEC.md`: API 계약
- `ARCHITECTURE.md`: 시스템 아키텍처
- `TEST-PLAN.md`: 테스트 계획
- `DESIGN-REVIEW.md`: 설계 결정 및 정합성 기준
- `AGENTS.md`: Codex 개발 지침

## 적용 전 확인
이 문서들은 대화에서 합의한 내용을 바탕으로 정리한 **초안 1.0**입니다. 실제 구현 전 `DATABASE.md`, `API-SPEC.md`, `DESIGN-REVIEW.md`의 상세 정합성을 확인하고, 배포 호스팅 및 Object Storage 제공자를 확정해야 합니다.

## 권장 Repository 구조
```text
spec-detective/
├── AGENTS.md
├── README.md
├── docs/
│   ├── PRD.md
│   ├── FUNCTIONAL-SPEC.md
│   ├── USER-FLOW.md
│   ├── DATABASE.md
│   ├── API-SPEC.md
│   ├── ARCHITECTURE.md
│   ├── TEST-PLAN.md
│   └── DESIGN-REVIEW.md
├── frontend/
└── backend/
```
