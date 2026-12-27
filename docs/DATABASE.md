# DATABASE — Spec Detective

- 문서 버전: 1.0
- 상태: Draft
- DB: Neon PostgreSQL

## 1. 설계 원칙
- UUID 기본키 사용.
- 모든 업무 데이터는 workspace 범위로 격리.
- 시간은 `TIMESTAMPTZ`로 UTC 저장.
- AI의 유연한 결과 구조는 JSONB를 사용하되 핵심 관계는 관계형 컬럼으로 관리.
- 요구사항 및 명세서 버전은 불변 레코드로 관리.
- 파일 원본은 Object Storage에 저장하고 DB에는 메타데이터만 저장.

## 2. 테이블 정의

### workspaces
- `id UUID PK`
- `session_token_hash TEXT UNIQUE NOT NULL`
- `current_role TEXT NOT NULL` — BUSINESS/DEVELOPER
- `demo_mode BOOLEAN NOT NULL DEFAULT TRUE`
- `created_at TIMESTAMPTZ NOT NULL`
- `expires_at TIMESTAMPTZ NOT NULL`

### projects
- `id UUID PK`
- `workspace_id UUID FK -> workspaces.id`
- `name VARCHAR(100) NOT NULL`
- `description VARCHAR(500)`
- `status TEXT NOT NULL`
- `created_at`, `updated_at TIMESTAMPTZ`

### requirements
현재 요구사항의 식별자와 현재 버전 포인터를 관리한다.
- `id UUID PK`
- `workspace_id UUID FK`
- `project_id UUID FK -> projects.id`
- `current_version_id UUID NULL`
- `status TEXT NOT NULL`
- `created_at`, `updated_at TIMESTAMPTZ`

### requirement_versions
- `id UUID PK`
- `requirement_id UUID FK`
- `version INTEGER NOT NULL`
- `title VARCHAR(200) NOT NULL`
- `original_content TEXT NOT NULL`
- `created_by_role TEXT NOT NULL`
- `created_at TIMESTAMPTZ NOT NULL`
- UNIQUE(`requirement_id`, `version`)

### source_files
- `id UUID PK`
- `workspace_id UUID FK`
- `requirement_id UUID FK`
- `filename TEXT NOT NULL`
- `mime_type TEXT NOT NULL`
- `file_size BIGINT NOT NULL`
- `storage_key TEXT NOT NULL`
- `extraction_status TEXT NOT NULL`
- `extracted_text TEXT NULL`
- `extraction_error TEXT NULL`
- `created_at`, `updated_at TIMESTAMPTZ`

### analyses
- `id UUID PK`
- `workspace_id UUID FK`
- `requirement_id UUID FK`
- `requirement_version_id UUID FK -> requirement_versions.id`
- `version INTEGER NOT NULL`
- `status TEXT NOT NULL`
- `summary TEXT NULL`
- `result JSONB NULL`
- `model_name TEXT NULL`
- `prompt_version TEXT NULL`
- `error_code TEXT NULL`
- `error_message TEXT NULL`
- `created_at`, `completed_at TIMESTAMPTZ NULL`
- UNIQUE(`requirement_version_id`, `version`)

### analysis_findings
- `id UUID PK`
- `analysis_id UUID FK -> analyses.id`
- `finding_type TEXT NOT NULL`
- `severity TEXT NOT NULL`
- `evidence_text TEXT NOT NULL`
- `description TEXT NOT NULL`
- `question TEXT NULL`
- `suggestion TEXT NULL`
- `review_status TEXT NOT NULL DEFAULT 'OPEN'`
- `source_file_id UUID NULL FK -> source_files.id`
- `page_number INTEGER NULL`
- `text_start_offset INTEGER NULL`
- `text_end_offset INTEGER NULL`
- `created_at`, `updated_at TIMESTAMPTZ`

### clarification_questions
- `id UUID PK`
- `analysis_id UUID FK -> analyses.id`
- `finding_id UUID NULL FK -> analysis_findings.id`
- `question TEXT NOT NULL`
- `answer TEXT NULL`
- `status TEXT NOT NULL`
- `created_at`, `answered_at TIMESTAMPTZ NULL`

### specifications
각 레코드는 특정 버전의 명세서를 나타낸다.
- `id UUID PK`
- `workspace_id UUID FK`
- `requirement_id UUID FK`
- `requirement_version_id UUID FK`
- `analysis_id UUID FK`
- `version INTEGER NOT NULL`
- `content JSONB NOT NULL`
- `status TEXT NOT NULL`
- `created_at`, `updated_at TIMESTAMPTZ`
- UNIQUE(`requirement_id`, `version`)

### comments
- `id UUID PK`
- `workspace_id UUID FK`
- `requirement_id UUID FK`
- `author_role TEXT NOT NULL`
- `content TEXT NOT NULL`
- `created_at TIMESTAMPTZ NOT NULL`

### approval_records
- `id UUID PK`
- `workspace_id UUID FK`
- `specification_id UUID FK -> specifications.id`
- `approver_role TEXT NOT NULL`
- `decision TEXT NOT NULL`
- `comment TEXT NULL`
- `created_at TIMESTAMPTZ NOT NULL`
- UNIQUE(`specification_id`, `approver_role`)

## 3. 관계
- Workspace 1:N Projects
- Project 1:N Requirements
- Requirement 1:N Requirement Versions
- Requirement Version 1:N Analyses
- Analysis 1:N Findings
- Analysis 1:N Clarification Questions
- Requirement Version 1:N Specifications
- Requirement 1:N Comments
- Specification 1:N Approval Records

## 4. 인덱스 권장
- `projects(workspace_id, created_at)`
- `requirements(workspace_id, project_id)`
- `requirement_versions(requirement_id, version)`
- `analyses(requirement_version_id, created_at)`
- `analysis_findings(analysis_id, severity, review_status)`
- `source_files(requirement_id, extraction_status)`
- `specifications(requirement_id, version)`
- `comments(requirement_id, created_at)`

## 5. 무결성 및 보안
- 모든 조회는 workspace 소유권을 검증한다.
- FK 삭제 정책은 업무 이력 보존을 우선해 기본적으로 CASCADE를 남용하지 않는다.
- 승인 기록은 과거 버전과 함께 보존한다.
- 세션 토큰 원문은 DB에 저장하지 않는다.
- `current_version_id`는 해당 requirement의 버전인지 서비스 계층 및 가능하면 DB 제약으로 검증한다.

## 6. 구현 전 확정 사항
- Object Storage 제공자 및 파일 삭제 정책.
- 세션 만료 및 정리 작업.
- 분석 재시도 시 analysis version 증가 정책.
- 댓글의 대상 범위를 요구사항 단위로 한정할지 명세서 단위까지 확장할지. MVP는 요구사항 단위로 한정한다.
