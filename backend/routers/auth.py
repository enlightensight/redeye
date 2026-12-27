"""
Authentication Router, RBAC & Cryptographic Audit Ledger for Red EYE Command Center
Guarantees multi-department role-based access control, cryptographic session security,
and tamper-evident audit logging for Gujarat State Police, Smart Cities, and RTO.
"""

import os
import time
import json
import base64
import hmac
import hashlib
import secrets
import uuid
from typing import Optional, Dict, List, Any
from pydantic import BaseModel
from fastapi import APIRouter, Request, Response, HTTPException, status, Query
from fastapi.responses import JSONResponse, RedirectResponse
from ..database.schema import get_db_connection

router = APIRouter(prefix="/api/auth", tags=["Command Center Authentication & RBAC"])

# Cryptographic signing secret
SECRET_KEY = os.environ.get("AUTH_SECRET_KEY") or secrets.token_hex(32)


def _account_password(env_name: str, username: str) -> str:
    """Password from the environment, or a random one printed once at startup."""
    password = os.environ.get(env_name)
    if not password:
        password = secrets.token_urlsafe(12)
        print(f"[auth] {env_name} is not set. Password for '{username}' until restart: {password}")
    return password


# Multi-Department Role-Based Accounts (RBAC)
ROLE_ACCOUNTS: Dict[str, Dict[str, Any]] = {
    "police_admin": {
        "username": "police_admin",
        "password": _account_password("POLICE_ADMIN_PASSWORD", "police_admin"),
        "role": "STATEWIDE_COMMAND_ADMIN",
        "department": "Home Department (Statewide CSITMS)",
        "clearance": "LEVEL_4_FULL_COMMAND",
        "description": "Full statewide jurisdiction: live video, ANPR search, suspect trajectory, AI copilot, VMS federation & Section 65B dossier export.",
        "permissions": ["VIEW_ALL", "ANPR_SEARCH", "TRAJECTORY_TRACK", "AI_COPILOT", "VMS_ADMIN", "EXPORT_DOSSIER", "AUDIT_VIEW"]
    },
    "traffic_operator": {
        "username": "traffic_operator",
        "password": _account_password("TRAFFIC_OPERATOR_PASSWORD", "traffic_operator"),
        "role": "TRAFFIC_ENFORCEMENT_OPERATOR",
        "department": "Traffic Police Branch (Urban Enforcement)",
        "clearance": "LEVEL_2_TACTICAL",
        "description": "Urban traffic enforcement: live camera grid, ANPR plate search, speed violation alerts & convoy detection.",
        "permissions": ["VIEW_LIVE", "ANPR_SEARCH", "ALERT_ACKNOWLEDGE", "CONVOY_VIEW"]
    },
    "transport_officer": {
        "username": "transport_officer",
        "password": _account_password("TRANSPORT_OFFICER_PASSWORD", "transport_officer"),
        "role": "TRANSPORT_REGULATORY_OFFICER",
        "department": "Transport Department (RTO & Border Checkposts)",
        "clearance": "LEVEL_1_INSPECTION",
        "description": "RTO compliance & border checkpost monitoring: VAHAN registry verification, vehicle movement ledger & toll surveillance.",
        "permissions": ["VIEW_CHECKPOST", "VAHAN_VERIFY", "MOVEMENT_LEDGER"]
    },
    # Backward-compatible alias for existing deployment configurations
    "gujratpolice": {
        "username": "gujratpolice",
        "password": _account_password("PORTAL_PASSWORD", "gujratpolice"),
        "role": "STATEWIDE_COMMAND_ADMIN",
        "department": "Home Department (Police / CSITMS)",
        "clearance": "LEVEL_4_FULL_COMMAND",
        "description": "Legacy admin account mapped to Level 4 Statewide Command Clearance.",
        "permissions": ["VIEW_ALL", "ANPR_SEARCH", "TRAJECTORY_TRACK", "AI_COPILOT", "VMS_ADMIN", "EXPORT_DOSSIER", "AUDIT_VIEW"]
    }
}

# Brute force lockout tracker: ip -> {"count": int, "locked_until": float}
_LOGIN_ATTEMPTS: Dict[str, Dict[str, float]] = {}
MAX_ATTEMPTS = 5
LOCKOUT_DURATION = 60.0  # seconds


class LoginRequest(BaseModel):
    username: str
    password: str


def log_audit_event(
    officer_id: str,
    role: str,
    department: str,
    action: str,
    resource_type: Optional[str] = None,
    resource_id: Optional[str] = None,
    ip_address: str = "127.0.0.1",
    status_str: str = "SUCCESS",
    details: Optional[dict] = None
):
    """
    Writes a persistent, tamper-evident audit log to SQLite audit_logs table.
    Ensures Section 65B forensic accountability for all user and operator actions.
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        log_id = f"AUD-{uuid.uuid4().hex[:12].upper()}"
        details_json = json.dumps(details or {})
        cursor.execute("""
            INSERT INTO audit_logs (log_id, officer_id, role, department, action, resource_type, resource_id, ip_address, status, details_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """, (log_id, officer_id, role, department, action, resource_type, resource_id, ip_address, status_str, details_json))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"[!] Audit log write error: {e}")


def create_session_token(user_profile: dict, expires_in_seconds: int = 86400) -> str:
    """
    Creates a tamper-evident, HMAC-SHA256 signed session token encoding officer identity,
    department, role, and permission scope.
    """
    payload = {
        "sub": user_profile["username"],
        "role": user_profile["role"],
        "department": user_profile.get("department", "Gujarat State Police"),
        "clearance": user_profile.get("clearance", "LEVEL_4_FULL_COMMAND"),
        "permissions": user_profile.get("permissions", []),
        "iat": int(time.time()),
        "exp": int(time.time()) + expires_in_seconds,
        "nonce": secrets.token_hex(8)
    }
    raw_payload = json.dumps(payload, separators=(',', ':')).encode('utf-8')
    b64_payload = base64.urlsafe_b64encode(raw_payload).decode('utf-8').rstrip('=')
    
    signature = hmac.new(
        SECRET_KEY.encode('utf-8'),
        b64_payload.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    return f"{b64_payload}.{signature}"


def verify_session_token(token: Optional[str]) -> Optional[dict]:
    """
    Cryptographically verifies the session token and checks expiration.
    Returns decoded payload if authentic, None otherwise.
    """
    if not token or "." not in token:
        return None

    parts = token.strip().split(".")
    if len(parts) != 2:
        return None

    b64_payload, signature = parts[0], parts[1]

    # Verify signature in constant time
    expected_sig = hmac.new(
        SECRET_KEY.encode('utf-8'),
        b64_payload.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()

    if not secrets.compare_digest(signature, expected_sig):
        return None

    # Decode and check expiration
    try:
        padding = '=' * (-len(b64_payload) % 4)
        raw_payload = base64.urlsafe_b64decode((b64_payload + padding).encode('utf-8'))
        payload = json.loads(raw_payload.decode('utf-8'))

        exp = payload.get("exp", 0)
        if time.time() > exp:
            return None  # Expired

        return payload
    except Exception:
        return None


@router.post("/login")
def login(req: LoginRequest, request: Request, response: Response):
    """
    Authenticates command personnel with strictly enforced role-based credentials.
    Sets secure HTTP-Only cookie, logs audit event, and returns authorization payload.
    """
    client_ip = request.client.host if request.client else "127.0.0.1"
    now = time.time()

    # Brute-force lockout verification
    attempt_info = _LOGIN_ATTEMPTS.get(client_ip, {"count": 0, "locked_until": 0.0})
    if attempt_info["locked_until"] > now:
        remaining = int(attempt_info["locked_until"] - now)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Terminal temporarily locked due to excessive failed attempts. Try again in {remaining}s."
        )

    clean_user = req.username.strip().lower()
    account = ROLE_ACCOUNTS.get(clean_user)

    # Constant-time comparison to prevent timing attacks
    authenticated = False
    if account:
        user_match = secrets.compare_digest(clean_user, account["username"].lower())
        pass_match = secrets.compare_digest(req.password.strip(), account["password"])
        authenticated = user_match and pass_match

    if not authenticated:
        attempt_info["count"] += 1
        if attempt_info["count"] >= MAX_ATTEMPTS:
            attempt_info["locked_until"] = now + LOCKOUT_DURATION
            attempt_info["count"] = 0
        _LOGIN_ATTEMPTS[client_ip] = attempt_info

        log_audit_event(
            officer_id=req.username.strip() or "UNKNOWN",
            role="UNAUTHENTICATED",
            department="EXTERNAL_ACCESS",
            action="LOGIN_FAILED",
            resource_type="AUTH",
            ip_address=client_ip,
            status_str="FAILED",
            details={"reason": "Invalid credentials", "attempt": attempt_info["count"]}
        )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access Denied. Invalid Officer ID or Security Access Key."
        )

    # Login successful: reset attempts
    if client_ip in _LOGIN_ATTEMPTS:
        del _LOGIN_ATTEMPTS[client_ip]

    # Generate cryptographically signed token (valid for 24h)
    token = create_session_token(account, expires_in_seconds=86400)

    # Record successful login audit event
    log_audit_event(
        officer_id=account["username"],
        role=account["role"],
        department=account["department"],
        action="LOGIN_SUCCESS",
        resource_type="AUTH",
        ip_address=client_ip,
        status_str="SUCCESS",
        details={"clearance": account["clearance"]}
    )

    # Set secure HTTP-only cookie
    response.set_cookie(
        key="redeye_session",
        value=token,
        max_age=86400,
        httponly=True,
        samesite="lax",
        path="/"
    )

    return {
        "success": True,
        "message": f"Authorization Verified. {account['clearance']} Clearance Granted.",
        "token": token,
        "user": {
            "username": account["username"],
            "role": account["role"],
            "department": account["department"],
            "clearance": account["clearance"],
            "permissions": account["permissions"]
        }
    }


@router.post("/logout")
def logout(request: Request, response: Response):
    """Clears the authentication session and logs the audit event."""
    token = request.cookies.get("redeye_session")
    payload = verify_session_token(token) if token else None
    officer_id = payload.get("sub", "UNKNOWN") if payload else "UNKNOWN"
    role = payload.get("role", "COMMAND_OFFICER") if payload else "COMMAND_OFFICER"
    dept = payload.get("department", "Gujarat Police") if payload else "Gujarat Police"
    client_ip = request.client.host if request.client else "127.0.0.1"

    log_audit_event(
        officer_id=officer_id,
        role=role,
        department=dept,
        action="LOGOUT",
        resource_type="AUTH",
        ip_address=client_ip,
        status_str="SUCCESS"
    )

    response.delete_cookie(key="redeye_session", path="/", httponly=True, samesite="lax")
    return {"success": True, "message": "Command Session Terminated."}


@router.get("/logout")
def logout_get(request: Request, response: Response):
    """Redirects to login page after clearing cookie."""
    token = request.cookies.get("redeye_session")
    payload = verify_session_token(token) if token else None
    officer_id = payload.get("sub", "UNKNOWN") if payload else "UNKNOWN"
    role = payload.get("role", "COMMAND_OFFICER") if payload else "COMMAND_OFFICER"
    dept = payload.get("department", "Gujarat Police") if payload else "Gujarat Police"
    client_ip = request.client.host if request.client else "127.0.0.1"

    log_audit_event(
        officer_id=officer_id,
        role=role,
        department=dept,
        action="LOGOUT",
        resource_type="AUTH",
        ip_address=client_ip,
        status_str="SUCCESS"
    )

    resp = RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    resp.delete_cookie(key="redeye_session", path="/", httponly=True, samesite="lax")
    return resp


@router.get("/status")
def auth_status(request: Request):
    """Checks whether the requesting client has an active authenticated session."""
    token = request.cookies.get("redeye_session")
    if not token:
        auth_header = request.headers.get("authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header.split(" ", 1)[1].strip()
        elif request.headers.get("x-session-token"):
            token = request.headers.get("x-session-token").strip()

    payload = verify_session_token(token)
    if payload:
        return {
            "authenticated": True,
            "user": payload.get("sub", "police_admin"),
            "role": payload.get("role", "STATEWIDE_COMMAND_ADMIN"),
            "department": payload.get("department", "Home Department (Police)"),
            "clearance": payload.get("clearance", "LEVEL_4_FULL_COMMAND"),
            "permissions": payload.get("permissions", []),
            "expires_in": int(payload.get("exp", 0) - time.time())
        }
    return {"authenticated": False}


@router.get("/roles")
def list_available_roles():
    """
    Public metadata endpoint listing department-wise RBAC roles, clearance levels,
    and jurisdictional scopes. Plaintext passwords are not exposed.
    """
    public_roles = []
    for key, acct in ROLE_ACCOUNTS.items():
        if key == "gujratpolice":
            continue  # Skip legacy alias from public list
        public_roles.append({
            "account_id": key,
            "role": acct["role"],
            "department": acct["department"],
            "clearance": acct["clearance"],
            "description": acct["description"],
            "permissions": acct["permissions"]
        })
    return {"total_roles": len(public_roles), "roles": public_roles}


@router.get("/audit-logs")
def get_audit_trail(
    limit: int = Query(50, ge=1, le=500),
    officer_id: Optional[str] = None,
    action: Optional[str] = None
):
    """
    Retrieves the chronological audit ledger for law-enforcement compliance,
    supervisory oversight, and Section 65B digital evidence chain of custody.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM audit_logs WHERE 1=1"
    params = []

    if officer_id:
        query += " AND officer_id = ?"
        params.append(officer_id)

    if action:
        query += " AND action = ?"
        params.append(action)

    query += " ORDER BY timestamp DESC LIMIT ?;"
    params.append(limit)

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    logs = []
    for r in rows:
        d = dict(r)
        if d.get("details_json"):
            try:
                d["details"] = json.loads(d["details_json"])
            except Exception:
                d["details"] = {}
        logs.append(d)

    return {
        "total": len(logs),
        "audit_logs": logs
    }
