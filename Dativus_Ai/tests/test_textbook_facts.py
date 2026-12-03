"""
교과서(노션 "Dativus 교과서")에 적힌 핵심 수치·경로가 코드와 같은지 확인하는 테스트.

코드를 바꾸다 이 테스트가 실패하면 버그가 아니라 "교과서가 낡았다"는 신호입니다.
코드 변경이 의도한 것이라면 FACTS의 값을 고치고, 표의 '단원' 칸에 적힌
교과서 단원도 함께 고쳐 주세요.

모듈을 import하지 않고 소스 텍스트만 읽으므로 임베딩 모델·DB 없이 바로 돌아갑니다.
    cd Dativus_Ai && pytest tests/test_textbook_facts.py -q
"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]  # 저장소 루트 (Dativus/)

# (설명, 단원, 파일 경로, 정규식) — 정규식이 파일에서 한 번 이상 찾아져야 통과
FACTS = [
    # 3단원 · 인증
    ("access 토큰 60분", "3", "server/src/main/resources/application.yml",
     r"expiration_time:\s*3600000\b"),
    ("refresh 토큰 7일", "3", "server/src/main/java/com/dativus/server/service/AuthService.java",
     r"REFRESH_TOKEN_DAYS\s*=\s*7\s*;"),
    ("FastAPI 비밀키 변수 이름 JWT_SECRET_KEY", "2·3", "Dativus_Ai/main.py",
     r'os\.getenv\("JWT_SECRET_KEY"\)'),
    ("채팅 API 분당 20회 제한", "5·13", "Dativus_Ai/main.py",
     r'@limiter\.limit\("20/minute"\)'),
    ("traces 최대 500개", "12·13", "Dativus_Ai/main.py",
     r"n\s*=\s*max\(1,\s*min\(n,\s*500\)\)"),

    # 1·2단원 · nginx 라우팅
    ("nginx: chat/stream → FastAPI", "1·2", "dativus-frontend/nginx.conf",
     r"location /api/v1/chat/stream\s*\{[^}]*fastapi:8000"),
    ("nginx: graph → FastAPI", "1·2", "dativus-frontend/nginx.conf",
     r"location /api/v1/graph\s*\{[^}]*fastapi:8000"),
    ("nginx: 나머지 /api → Spring", "1·2", "dativus-frontend/nginx.conf",
     r"location /api\s*\{[^}]*spring:8080"),

    # 1단원 · 모델
    ("빠른 판단 LLM = llama-3.1-8b-instant", "1", "Dativus_Ai/ai_core/nodes.py",
     r'external_llm\s*=\s*ChatGroq\([^\n]*llama-3\.1-8b-instant'),
    ("폴백 LLM = qwen2.5:14b", "1", "Dativus_Ai/ai_core/nodes.py",
     r'local_llm\s*=\s*ChatOllama\(model="qwen2\.5:14b"'),
    ("임베딩 = bge-m3", "1·9", "Dativus_Ai/ai_core/nodes.py",
     r"SentenceTransformer\('BAAI/bge-m3'\)"),
    ("프론트는 최근 대화 4개만 전송", "1·11", "dativus-frontend/src/hooks/useChatSession.js",
     r"history:\s*currentMessageArray\.slice\(-4\)"),

    # 5단원 · 그래프 골격
    ("진입점 supervisor", "5", "Dativus_Ai/ai_core/router.py",
     r'set_entry_point\("supervisor"\)'),
    ("RECURSION_LIMIT 50", "5", "Dativus_Ai/ai_core/router.py",
     r"RECURSION_LIMIT\s*=\s*50\b"),
    ("clarify → END", "6", "Dativus_Ai/ai_core/router.py",
     r'add_edge\("clarify",\s*END\)'),
    ("revision → persona_agent", "8", "Dativus_Ai/ai_core/router.py",
     r'add_edge\("revision_agent",\s*"persona_agent"\)'),
    ("expert_tools → expert_agent_react", "7", "Dativus_Ai/ai_core/router.py",
     r'add_edge\("expert_tools",\s*"expert_agent_react"\)'),
    ("백오프: 3회 시도, 2**attempt 대기", "5·10", "Dativus_Ai/ai_core/nodes.py",
     r"def _invoke_with_backoff\(llm, prompt, max_retries=3\)[\s\S]*?wait = 2 \*\* attempt"),

    # 6단원 · 라우팅
    ("커스텀 에이전트 자동 선택 0.38", "8", "Dativus_Ai/ai_core/nodes.py",
     r"_CUSTOM_AGENT_AUTO_THRESHOLD\s*=\s*0\.38\b"),
    ("skip 표식이면 역질문 안 함", "6", "Dativus_Ai/ai_core/nodes.py",
     r"'\[skip\]' in query"),

    # 7단원 · 세 부서
    ("재검색은 시도 2회 미만일 때 selective_search로", "7", "Dativus_Ai/ai_core/nodes.py",
     r'grade == "rewrite" and attempts < 2:\s*return "selective_search"'),
    ("ReAct 도구 라운드 상한 3", "7", "Dativus_Ai/ai_core/nodes.py",
     r"_MAX_TOOL_ROUNDS\s*=\s*3\b"),
    ("코딩 부서 문서 청크 2개", "7", "Dativus_Ai/ai_core/nodes.py",
     r"def code_search_node[\s\S]*?n_results=2"),

    # 8단원 · 후처리
    ("critic 재작성 2회 후 강제 통과", "8", "Dativus_Ai/ai_core/nodes.py",
     r"if count >= 2:\s*\n\s*print\(\"🚨 \[Critic\] 수정 한도"),
    ("폴백 검사가 재작성 상한보다 먼저 (알려진 이슈)", "8·13", "Dativus_Ai/ai_core/nodes.py",
     r'def critic_node[\s\S]*?if state\.get\("fallback_mode", False\):[\s\S]*?if count >= 2:'),
    ("대시보드 차트 최대 6개", "8", "Dativus_Ai/ai_core/nodes.py",
     r'merged\["charts"\]\s*=\s*list\(existing_charts\.values\(\)\)\[:6\]'),

    # 9단원 · 메모리·GraphRAG
    ("에피소드 최대 50개", "9", "Dativus_Ai/database/memory_store.py",
     r"_MAX_EPISODES\s*=\s*50\b"),
    ("시맨틱 통합 20개마다", "9", "Dativus_Ai/database/memory_store.py",
     r"CONSOLIDATE_THRESHOLD\s*=\s*20\b"),
    ("엔티티 시맨틱 매칭 0.42", "9", "Dativus_Ai/database/graph_store.py",
     r"def find_query_entities_semantic\([^)]*threshold: float = 0\.42"),
    ("엔티티 병합 0.88 / 관계 병합 0.85", "9", "Dativus_Ai/ai_core/nodes.py",
     r"merge_similar_entities\(ws_id, model, threshold=0\.88\)[\s\S]*?merge_similar_predicates\(ws_id, model, threshold=0\.85\)"),

    # 10단원 · SSE
    ("keep-alive 3초", "10", "Dativus_Ai/main.py",
     r"asyncio\.wait_for\(queue\.get\(\),\s*timeout=3\.0\)"),
    ("keep-alive는 주석 줄", "10", "Dativus_Ai/main.py",
     r'": keep-alive ping\\n\\n"'),
    ("답변 단어 간격 8ms", "10", "Dativus_Ai/main.py",
     r"asyncio\.sleep\(0\.008\)"),

    # 11단원 · 프론트
    ("401/403/429별 안내 문구", "11", "dativus-frontend/src/hooks/useChatSession.js",
     r"error\.status === 401[\s\S]*?error\.status === 403[\s\S]*?error\.status === 429"),
]


def _read(rel: str) -> str:
    path = ROOT / rel
    if not path.exists():
        pytest.skip(f"{rel} 없음 (부분 체크아웃)")
    return path.read_text(encoding="utf-8")


@pytest.mark.parametrize("desc,unit,rel,pattern", FACTS, ids=[f[0] for f in FACTS])
def test_textbook_fact_matches_code(desc, unit, rel, pattern):
    assert re.search(pattern, _read(rel)), (
        f"교과서 {unit}단원의 '{desc}' 설명이 {rel}와 더 이상 맞지 않습니다. "
        f"코드 변경이 의도한 것이면 교과서와 이 테스트를 함께 고치세요."
    )
