"""
SENTINEL-AI Live SOC Web Console — FastAPI Backend
Zero-Node, ultra-lightweight (~35 MB RAM) real-time SOC server powering all 6 screens:
  1. RBAC Login (engineer: full control | analyst: read-only)
  2. Executive SOC Dashboard (live daemon health, KPIs, multi-user SSH sessions, SSE feed)
  3. Live Biometric Keystroke Waveform & Risk Inspector
  4. Autonomous Defense Ladder & iptables Quarantine / Whitelist Console
  5. Wazuh SIEM 100200-100203 & MITRE ATT&CK JSON Inspector
  6. Live AI Defense Policy & Hot-Reload Threshold Configuration + User Profiles
"""

import asyncio
from contextlib import asynccontextmanager
import json
import os
from typing import Any, Dict, Optional

from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from src.web.auth import AuthStore
from src.web.system_bridge import SystemBridge


COOKIE_NAME = "sentinel_session"


class LoginRequest(BaseModel):
    username: str
    password: str


class IPRequest(BaseModel):
    ip: str


class TerminateSessionRequest(BaseModel):
    user: str = ""
    src_ip: str = "-"


class PolicyUpdateRequest(BaseModel):
    defense_mode: Optional[str] = None
    unenrolled_policy: Optional[str] = None
    min_keystrokes_for_inference: Optional[int] = None
    session_timeout_seconds: Optional[int] = None
    thinking_pause_ms: Optional[int] = None
    thinking_pause_cap_ms: Optional[int] = None
    anomaly_threshold: Optional[float] = None
    audit_threshold: Optional[float] = None
    terminate_threshold: Optional[float] = None
    isolate_threshold: Optional[float] = None
    min_streak_for_terminate: Optional[int] = None
    block_duration_minutes: Optional[int] = None


def create_app(
    base_dir: Optional[str] = None,
    config_path: Optional[str] = None,
    alerts_file: Optional[str] = None,
    users_file: Optional[str] = None,
) -> FastAPI:
    resolved_base = base_dir or os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    bridge = SystemBridge(base_dir=resolved_base, config_path=config_path, alerts_file=alerts_file)
    auth = AuthStore(users_file=users_file or os.path.join(resolved_base, "config", "web_users.json"))
    static_dir = os.path.join(os.path.dirname(__file__), "static")

    shutdown_event = asyncio.Event()

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        yield
        shutdown_event.set()

    app = FastAPI(
        title="SENTINEL-AI SOC Komuta Konsolu",
        description="Autonomous Insider Threat Biometric Defense — Live Web Console",
        version="3.0.0",
        lifespan=lifespan,
    )
    app.state.bridge = bridge
    app.state.auth = auth
    app.state.shutdown_event = shutdown_event

    def get_current_user(request: Request) -> Dict[str, Any]:
        token = request.cookies.get(COOKIE_NAME, "")
        if not token:
            auth_hdr = request.headers.get("Authorization", "")
            if auth_hdr.startswith("Bearer "):
                token = auth_hdr[7:].strip()
        user = auth.verify_token(token)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Oturum doğrulanmadı. Lütfen giriş yapın.",
            )
        return user

    def require_engineer(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
        if user.get("role") != "engineer":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bu işlem için Güvenlik Mühendisi (engineer) yetkisi gereklidir.",
            )
        return user

    # ---- Auth Endpoints ----
    @app.post("/api/auth/login")
    def api_login(req: LoginRequest, response: Response):
        user = auth.authenticate(req.username, req.password)
        if not user:
            raise HTTPException(status_code=401, detail="Geçersiz kullanıcı adı veya parola.")
        token = auth.issue_token(user)
        response.set_cookie(
            key=COOKIE_NAME,
            value=token,
            httponly=True,
            samesite="lax",
            max_age=8 * 3600,
        )
        return {"ok": True, "user": user}

    @app.post("/api/auth/logout")
    def api_logout(response: Response):
        response.delete_cookie(COOKIE_NAME)
        return {"ok": True}

    @app.get("/api/auth/me")
    def api_me(user: Dict[str, Any] = Depends(get_current_user)):
        return {"authenticated": True, "user": user}

    # ---- Read-Only SOC Telemetry Endpoints (analyst + engineer) ----
    @app.get("/api/overview")
    def api_overview(user: Dict[str, Any] = Depends(get_current_user)):
        return bridge.get_overview()

    @app.get("/api/sessions/{session_id}")
    def api_session_trace(session_id: str, limit: int = 80, user: Dict[str, Any] = Depends(get_current_user)):
        return bridge.get_session_trace(session_id, limit=min(limit, 300))

    @app.get("/api/siem/events")
    def api_siem_events(
        limit: int = 150,
        action: str = "",
        query: str = "",
        user: Dict[str, Any] = Depends(get_current_user),
    ):
        events = bridge.read_events(limit=min(limit, 500))
        events = list(reversed(events))
        if action:
            events = [e for e in events if e.get("action_taken") == action]
        if query:
            q = query.lower()
            events = [e for e in events if q in json.dumps(e, ensure_ascii=False).lower()]
        return {
            "count": len(events),
            "alerts_file": bridge.resolve_alerts_file(),
            "events": events,
            "wazuh_native": bridge.read_wazuh_native_alerts(limit=30),
        }

    @app.get("/api/firewall")
    def api_firewall(user: Dict[str, Any] = Depends(get_current_user)):
        return bridge.get_firewall_state()

    @app.get("/api/policy")
    def api_get_policy(user: Dict[str, Any] = Depends(get_current_user)):
        return {
            "config": bridge.get_config(),
            "profiles": bridge.get_profiles(),
            "health": bridge.get_service_health(),
        }

    # ---- Live Server-Sent Events Stream (Tails alerts.json in real time) ----
    @app.get("/api/stream")
    async def api_stream(request: Request, user: Dict[str, Any] = Depends(get_current_user)):
        async def event_generator():
            path = bridge.resolve_alerts_file()
            last_size = os.path.getsize(path) if os.path.exists(path) else 0
            yield f"event: connected\ndata: {json.dumps({'alerts_file': path})}\n\n"
            heartbeat_ticks = 0
            try:
                while not shutdown_event.is_set():
                    if await request.is_disconnected():
                        break
                    try:
                        if os.path.exists(path):
                            size = os.path.getsize(path)
                            if size < last_size:
                                last_size = 0  # log rotated
                            if size > last_size:
                                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                                    f.seek(last_size)
                                    chunk = f.read()
                                    last_size = f.tell()
                                for ln in chunk.splitlines():
                                    ln = ln.strip()
                                    if not ln:
                                        continue
                                    try:
                                        ev = json.loads(ln)
                                        yield f"event: alert\ndata: {json.dumps(ev, ensure_ascii=False)}\n\n"
                                    except json.JSONDecodeError:
                                        continue
                    except OSError:
                        pass

                    heartbeat_ticks += 1
                    if heartbeat_ticks >= 15:
                        heartbeat_ticks = 0
                        yield "event: ping\ndata: {}\n\n"
                    try:
                        await asyncio.wait_for(shutdown_event.wait(), timeout=0.5)
                        break
                    except asyncio.TimeoutError:
                        pass
            except asyncio.CancelledError:
                return

        return StreamingResponse(event_generator(), media_type="text/event-stream")

    # ---- Write / Enforcement Endpoints (engineer ONLY — RBAC 403 for analyst) ----
    @app.post("/api/firewall/block")
    def api_fw_block(req: IPRequest, user: Dict[str, Any] = Depends(require_engineer)):
        try:
            state = bridge.block_ip(req.ip)
            return {"ok": True, "firewall": state}
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

    @app.post("/api/firewall/unblock")
    def api_fw_unblock(req: IPRequest, user: Dict[str, Any] = Depends(require_engineer)):
        try:
            state = bridge.unblock_ip(req.ip)
            return {"ok": True, "firewall": state}
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

    @app.post("/api/firewall/unblock-all")
    def api_fw_unblock_all(user: Dict[str, Any] = Depends(require_engineer)):
        state = bridge.unblock_all()
        return {"ok": True, "firewall": state}

    @app.post("/api/firewall/whitelist/add")
    def api_wl_add(req: IPRequest, user: Dict[str, Any] = Depends(require_engineer)):
        try:
            state = bridge.add_whitelist_ip(req.ip)
            return {"ok": True, "firewall": state}
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

    @app.post("/api/firewall/whitelist/remove")
    def api_wl_remove(req: IPRequest, user: Dict[str, Any] = Depends(require_engineer)):
        try:
            state = bridge.remove_whitelist_ip(req.ip)
            return {"ok": True, "firewall": state}
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

    @app.post("/api/sessions/{session_id}/terminate")
    def api_terminate_session(
        session_id: str,
        req: TerminateSessionRequest = TerminateSessionRequest(),
        user: Dict[str, Any] = Depends(require_engineer),
    ):
        try:
            res = bridge.terminate_session_manual(
                session_id=session_id,
                username=req.user,
                src_ip=req.src_ip,
                actor=user.get("username", "admin"),
            )
            return res
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

    @app.put("/api/policy")
    def api_update_policy(req: PolicyUpdateRequest, user: Dict[str, Any] = Depends(require_engineer)):
        updates = {k: v for k, v in req.model_dump().items() if v is not None}
        cfg = bridge.save_config(updates)
        return {
            "ok": True,
            "message": "Politika config.yaml üzerine kaydedildi; çalışan daemon 2 sn içinde sıcak-yükleyecektir.",
            "config": cfg,
        }

    # ---- Static SPA Frontend ----
    if os.path.isdir(static_dir):
        app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/favicon.ico")
    def favicon():
        return Response(status_code=204)

    @app.get("/")
    def serve_index():
        index_path = os.path.join(static_dir, "index.html")
        if os.path.exists(index_path):
            return FileResponse(index_path)
        return JSONResponse({"status": "SENTINEL-AI API online", "docs": "/docs"})

    return app


app = create_app()
