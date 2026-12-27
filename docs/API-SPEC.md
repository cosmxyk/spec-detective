# API-SPEC — Spec Detective

- 문서 버전: 1.0
- 상태: Draft
- Base Path: `/api/v1`

## 1. 공통 규칙
- JSON 응답은 `{ "data": ..., "meta": ... }` 구조.
- 오류 응답은 `{ "error": { "code": ..., "message": ..., "details": [...] }, "meta": ... }`.
- 식별자는 UUID.
- 시간은 UTC ISO 8601.
- 데모 세션은 HttpOnly Cookie로 전달한다.
- 모든 리소스 접근은 서버에서 workspace 소유권을 검증한다.

## 2. Workspace
| Method | Path | 설명 |
|---|---|---|
| POST | `/workspaces/demo` | 데모 워크스페이스 생성 |
| GET | `/workspaces/me` | 현재 워크스페이스 조회 |
| PATCH | `/workspaces/me/role` | 데모 역할 전환 |

## 2.1 Health Check
| Method | Path | 설명 |
|---|---|---|
| GET | `/health` | Backend가 요청을 처리할 수 있는지 확인 |

Base Path `/api/v1`을 포함한 전체 경로는 `/api/v1/health`다. 성공 시 HTTP 200과 공통 응답 구조를 반환한다.

```json
{ "data": { "status": "ok" }, "meta": {} }
```

검증 테스트: `backend/tests/test_health.py::test_health_check_returns_unchanged_success_envelope`.

역할 전환 요청:
```json
{ "role": "DEVELOPER" }
```
허용 역할: `BUSINESS`, `DEVELOPER`.

## 3. Project
| Method | Path | 설명 |
|---|---|---|
| POST | `/projects` | 프로젝트 생성 |
| GET | `/projects` | 프로젝트 목록 |
| GET | `/projects/{project_id}` | 프로젝트 상세 |

프로젝트 생성:
```json
{ "name": "Commerce Order Cancellation", "description": "주문 취소 기능 개선" }
```

## 4. Requirement
| Method | Path | 설명 |
|---|---|---|
| POST | `/projects/{project_id}/requirements` | 요구사항 생성 |
| GET | `/requirements/{requirement_id}` | 요구사항 상세 |
| PATCH | `/requirements/{requirement_id}` | 요구사항 수정 및 새 버전 생성 |
| GET | `/requirements/{requirement_id}/versions` | 버전 목록 |

요구사항 생성:
```json
{
  "title": "주문 취소 기능 개선",
  "original_content": "사용자가 홈페이지에서 주문을 취소할 수 있도록 개선해 주세요."
}
```

수정 시 전달된 필드만 반영하되, 실제 변경이 발생하면 새 `requirement_version`을 생성한다. 과거 버전은 수정하지 않는다.

## 5. File
| Method | Path | 설명 |
|---|---|---|
| POST | `/requirements/{requirement_id}/files` | multipart 파일 업로드 |
| GET | `/files/{file_id}` | 파일 메타데이터 및 추출 상태 |
| POST | `/files/{file_id}/retry-extraction` | 추출 재시도 |

- 지원 형식: PDF, DOCX, XLSX, PPTX, PNG, JPG, JPEG, WEBP
- 파일당 최대 20MB
- 파일 확장자와 실제 MIME/시그니처를 검증한다.
- 파일 추출이 완료되지 않은 상태에서 분석 요청이 오면 `409 RESOURCE_CONFLICT`.

## 6. Analysis
| Method | Path | 설명 |
|---|---|---|
| POST | `/requirements/{requirement_id}/analyze` | 현재 요구사항 버전 분석 요청 |
| GET | `/analyses/{analysis_id}` | 분석 상태 및 요약 조회 |
| GET | `/requirements/{requirement_id}/analyses/latest` | 최신 버전의 최신 분석 결과 |
| PATCH | `/findings/{finding_id}` | Finding 검토 상태 변경 |

분석 요청:
```json
{ "analysis_scope": ["MISSING", "AMBIGUOUS", "CONFLICT", "ASSUMPTION"] }
```
응답은 `202 Accepted`이며 `analysis_id`와 `QUEUED` 상태를 반환한다.

Finding 검토:
```json
{ "review_status": "CONFIRMED", "comment": "현업 담당자 확인 완료" }
```

Analysis 상태: `QUEUED`, `PROCESSING`, `COMPLETED`, `FAILED`.

## 7. Clarification Questions
| Method | Path | 설명 |
|---|---|---|
| POST | `/analyses/{analysis_id}/questions/{question_id}/answer` | 질문 답변 |

```json
{ "answer": "결제 완료 후 배송 준비 전까지는 취소할 수 있습니다." }
```
답변은 원본 분석 결과를 덮어쓰지 않고 이력으로 보존한다.

## 8. Specification
| Method | Path | 설명 |
|---|---|---|
| POST | `/requirements/{requirement_id}/specifications` | 명세서 버전 생성 |
| GET | `/specifications/{specification_id}` | 명세서 조회 |
| POST | `/specifications/{specification_id}/revisions` | 수정 내용을 반영한 새 버전 생성 |
| GET | `/specifications/{specification_id}/versions/compare?from=1&to=2` | 버전 비교 |

명세서 생성 요청:
```json
{
  "analysis_id": "uuid",
  "include_unresolved_findings": true
}
```
미해결 항목을 포함하는 경우 `open_questions`에 명시한다. 기존 명세서 레코드를 덮어쓰지 않는다.

명세서 구조:
```json
{
  "overview": { "purpose": "", "scope": "", "actors": [] },
  "functional_requirements": [],
  "business_rules": [],
  "process_flow": [],
  "exception_handling": [],
  "acceptance_criteria": [],
  "open_questions": [],
  "source_references": []
}
```

## 9. Collaboration
| Method | Path | 설명 |
|---|---|---|
| POST | `/requirements/{requirement_id}/comments` | 댓글 등록 |
| GET | `/requirements/{requirement_id}/comments` | 댓글 목록 |

댓글 등록:
```json
{ "content": "배송 준비 상태에서도 취소할 수 있도록 검토해 주세요." }
```
작성 역할은 서버 세션의 `current_role`에서 가져오며 클라이언트 입력을 신뢰하지 않는다.

## 10. Approval
| Method | Path | 설명 |
|---|---|---|
| POST | `/specifications/{specification_id}/approvals` | 승인 또는 반려 |
| GET | `/specifications/{specification_id}/approvals` | 승인 현황 조회 |

요청:
```json
{ "decision": "APPROVED", "comment": "요구사항 및 업무 규칙 확인 완료" }
```
승인 역할은 서버 세션에서 가져온다. 같은 specification 버전에서 역할별 중복 결정을 허용하지 않는다. 변경 후 새 버전에서 다시 승인한다.

## 11. 공통 오류
| HTTP | Code | 의미 |
|---|---|---|
| 400 | BAD_REQUEST | 잘못된 요청 |
| 401 | UNAUTHORIZED | 세션 유효하지 않음 |
| 403 | FORBIDDEN | 권한 없음 |
| 404 | RESOURCE_NOT_FOUND | 리소스 없음 |
| 409 | RESOURCE_CONFLICT | 상태 충돌 |
| 413 | FILE_TOO_LARGE | 파일 크기 초과 |
| 415 | UNSUPPORTED_MEDIA_TYPE | 지원하지 않는 형식 |
| 422 | VALIDATION_ERROR | 입력 검증 실패 |
| 429 | RATE_LIMIT_EXCEEDED | 요청 제한 |
| 500 | INTERNAL_SERVER_ERROR | 서버 오류 |
| 502 | AI_PROVIDER_ERROR | AI 제공자 오류 |
| 503 | SERVICE_UNAVAILABLE | 서비스 이용 불가 |

오류 응답 예시 (요청 검증 실패):

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "요청 데이터가 올바르지 않습니다.",
    "details": [{ "field": "body.count", "reason": "invalid value" }]
  },
  "meta": {}
}
```

HTTP 오류의 `message`는 상태에 맞는 안전한 공개 메시지다. HTTP 예외의 내부 `detail`, 예상하지 못한 예외 내용, Stack Trace 및 서버 경로는 응답에 포함하지 않는다. 각 오류 상태의 `details`는 기본적으로 빈 배열이며, 422 검증 오류에는 입력값을 포함하지 않는 `field`와 `reason`만 담는다.

오류 응답 검증은 `backend/tests/test_health.py`의 404, 422, HTTPException 및 500 테스트에서 수행한다.

## 12. API 보안
- 세션 토큰은 HttpOnly Cookie 사용.
- CSRF 방어 적용.
- CORS는 명시된 Frontend Origin만 허용.
- 서버에서 모든 리소스의 workspace 소유권 확인.
- API Key 및 스토리지 자격증명은 서버 환경변수로만 보관.
