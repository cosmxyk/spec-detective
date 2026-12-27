# DESIGN-REVIEW — Spec Detective

- 문서 버전: 1.0
- 상태: 설계 기준 초안

## 1. 목적
PRD, 기능 명세, 사용자 흐름, DB, API, 아키텍처, 테스트 계획 간 충돌을 줄이고 구현 기준을 통일한다.

## 2. 최종 설계 결정

### ADR-001 아키텍처
Modular Monolith. Backend는 도메인 모듈로 나누며 MVP에서 마이크로서비스를 도입하지 않는다.

### ADR-002 데모 세션
회원가입 없이 데모 워크스페이스를 생성한다. 세션 토큰 원문은 저장하지 않고 해시만 저장한다.

### ADR-003 역할
`current_role`은 서버 세션에 저장한다. 클라이언트가 전달한 `author_role` 또는 `approver_role`을 신뢰하지 않는다. 데모에서는 역할 전환을 허용한다.

### ADR-004 요구사항 버전
요구사항 변경 시 `requirement_versions`에 새 레코드를 생성한다. 기존 버전은 불변이다. 분석은 `requirement_version_id`에 연결한다.

### ADR-005 분석 처리
분석은 비동기로 접수한다. 상태는 `QUEUED`, `PROCESSING`, `COMPLETED`, `FAILED`. `GET /analyses/{analysis_id}`로 상태를 확인한다.

초기 개발에서는 BackgroundTasks를 사용할 수 있으나, 작업 유실 위험을 인지하고 실행 계층을 분리한다. 운영 환경에서는 영속 작업 큐 도입 여부를 결정한다.

### ADR-006 파일 처리
파일 원본은 Object Storage에 저장한다. DB에는 메타데이터와 storage_key를 저장한다. 파일 추출이 끝나지 않으면 분석 요청을 거부한다.

### ADR-007 명세서 버전
명세서 변경은 기존 레코드 수정이 아니라 새 버전 생성이다. 명세서는 특정 요구사항 버전과 분석에 연결된다.

### ADR-008 승인
승인은 명세서 버전별로 관리한다. 동일 버전에서 BUSINESS와 DEVELOPER가 모두 승인해야 APPROVED다. 반려가 있으면 REJECTED다. 새 버전은 재승인 대상이다.

### ADR-009 Finding 유형
`MISSING`, `AMBIGUOUS`, `CONFLICT`, `ASSUMPTION`으로 통일한다. 예외 상황은 분석 관점으로 다루며 별도 Finding Type으로 추가하지 않는다.

### ADR-010 저장소
Neon PostgreSQL. MVP에서 pgvector는 필수 아님.

## 3. API 정합성
- Base Path는 `/api/v1`.
- 역할 전환: `PATCH /workspaces/me/role`.
- 분석 상태: `GET /analyses/{analysis_id}`.
- 명세서 수정은 새 버전 생성 endpoint를 사용.
- 승인 역할은 세션에서 결정.
- 파일 추출 중 분석 요청은 409.

## 4. 데이터 정합성
- 모든 업무 테이블에 workspace 식별 또는 부모 리소스 경유 소유권 검증 적용.
- 분석은 특정 requirement version에 연결.
- 명세서는 requirement version 및 analysis에 연결.
- 승인 기록은 특정 specification 레코드(버전)에 연결.
- Finding 근거는 source_file_id, page_number, text offsets 및 evidence_text로 추적 가능.

## 5. 미확정 운영 결정
다음 항목은 코드 구현 전에 실제 제공자 및 배포 제약을 확인해 확정한다.
1. Backend 호스팅 제공자
2. Object Storage 제공자
3. 분석 작업의 영속 큐 사용 여부
4. 쿠키 도메인 및 CSRF 구성
5. 파일 보존 및 삭제 정책

## 6. 문서 변경 규칙
API 또는 DB 계약이 변경되면 관련 문서와 테스트를 함께 수정한다. 설계 변경은 영향 범위와 이유를 기록한다.
