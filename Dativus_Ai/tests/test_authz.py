"""워크스페이스 권한 판정(ai_core/authz.py) 테스트 — 토큰 기준 격리가 유지되는지 검증."""
import unittest

from ai_core.authz import (
    WorkspaceAccessDenied,
    filter_traces_for_workspace,
    resolve_workspace,
)

TOKEN = {"user_id": "u1", "workspace_id": "ws-A"}


class TestResolveWorkspace(unittest.TestCase):
    def test_empty_request_uses_token_workspace(self):
        self.assertEqual(resolve_workspace(None, TOKEN), "ws-A")
        self.assertEqual(resolve_workspace("", TOKEN), "ws-A")
        # 프론트 localStorage에 문자열 'null'이 들어가는 경우
        self.assertEqual(resolve_workspace("null", TOKEN), "ws-A")

    def test_same_workspace_allowed(self):
        self.assertEqual(resolve_workspace("ws-A", TOKEN), "ws-A")

    def test_other_workspace_denied(self):
        with self.assertRaises(WorkspaceAccessDenied):
            resolve_workspace("ws-B", TOKEN)

    def test_token_without_workspace_denied(self):
        with self.assertRaises(WorkspaceAccessDenied):
            resolve_workspace("ws-A", {"user_id": "u1"})


class TestFilterTraces(unittest.TestCase):
    def test_only_own_workspace_returned(self):
        records = [
            {"trace_id": "1", "workspace_id": "ws-A"},
            {"trace_id": "2", "workspace_id": "ws-B"},
            {"trace_id": "3", "workspace_id": "ws-A"},
        ]
        result = filter_traces_for_workspace(records, "ws-A")
        self.assertEqual([r["trace_id"] for r in result], ["1", "3"])


if __name__ == "__main__":
    unittest.main()
