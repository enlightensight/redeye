"""
Camera list. Every camera is added by the user and stored in the local database.
"""

from typing import Any, Dict, List, Optional
from urllib.parse import urlsplit, urlunsplit

from backend.config import RTSP_USERNAME, RTSP_PASSWORD
from .schema import get_db_connection

_COLUMNS = "camera_id AS cam_id, name, city, district, latitude AS lat, longitude AS lng, stream_url"


def get_cameras() -> List[Dict[str, Any]]:
    """Returns the user's active cameras."""
    conn = get_db_connection()
    try:
        rows = conn.execute(f"SELECT {_COLUMNS} FROM cameras WHERE status = 'ACTIVE' ORDER BY camera_id;").fetchall()
    finally:
        conn.close()
    return [dict(r) for r in rows]


def get_camera(camera_id: str) -> Optional[Dict[str, Any]]:
    conn = get_db_connection()
    try:
        row = conn.execute(f"SELECT {_COLUMNS} FROM cameras WHERE camera_id = ?;", (camera_id,)).fetchone()
    finally:
        conn.close()
    return dict(row) if row else None


def get_stream_source(camera_id: str) -> str:
    """
    Returns what OpenCV should open for this camera: an RTSP or HTTP address, a video
    file path, or a webcam number. Empty if the camera is unknown or has no address.
    """
    cam = get_camera(camera_id)
    source = cam["stream_url"] if cam else ""
    # The shared login from .env is only used for RTSP addresses that have none of their own.
    if RTSP_USERNAME and source.startswith("rtsp://") and "@" not in urlsplit(source).netloc:
        source = source.replace("rtsp://", f"rtsp://{RTSP_USERNAME}:{RTSP_PASSWORD}@", 1)
    return source


def hide_login(url: str) -> str:
    """Removes the username and password from an address before it is sent to a browser."""
    if "://" not in url:
        return url
    parts = urlsplit(url)
    return urlunsplit(parts._replace(netloc=parts.netloc.rpartition("@")[2]))
