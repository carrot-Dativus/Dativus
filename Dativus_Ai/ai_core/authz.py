"""
워크스페이스 권한 판정 헬퍼.

FastAPI 엔드포인트가 "이 요청이 어느 워크스페이스의 데이터에 접근하는가"를
JWT 토큰 기준으로 결정하도록 한 곳에 모아 둔다. 무거운 의존성(LLM, 임베딩)이 없어
단위 테스트에서 그대로 import 할 수 있다.

원칙: 워크스페이스는 Spring이 서명한 토큰의 workspace_id가 기준이다.
요청 body/쿼리에 담긴 workspace_id는 토큰 값과 같을 때만 인정한다.
워크스페이스 전환은 Spring의 /api/v1/workspaces/{id}/switch 에서 새 토큰을 받아 처리한다.
"""


class WorkspaceAccessDenied(Exception):
    """요청한 워크스페이스가 토큰의 워크스페이스와 다를 때."""


def resolve_workspace(requested_ws, token_payload: dict) -> str:
    """토큰의 workspace_id를 반환한다.

    requested_ws가 비어 있으면 토큰 값을 그대로 쓰고,
    값이 있는데 토큰과 다르면 WorkspaceAccessDenied를 던진다.
    토큰에 workspace_id가 없으면 WorkspaceAccessDenied를 던진다.
    """
    token_ws = (token_payload or {}).get("workspace_id")
    if not token_ws:
        raise WorkspaceAccessDenied("토큰에 workspace_id가 없습니다.")
    requested = str(requested_ws).strip() if requested_ws is not None else ""
    if requested and requested.lower() != "null" and requested != str(token_ws):
        raise WorkspaceAccessDenied("토큰의 워크스페이스와 요청한 워크스페이스가 다릅니다.")
    return str(token_ws)


def filter_traces_for_workspace(records: list, workspace_id: str) -> list:
    """다른 워크스페이스의 트레이스를 제외한다."""
    return [r for r in records if r.get("workspace_id") == workspace_id]
