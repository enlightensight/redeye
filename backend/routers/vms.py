"""
VMS Federation Router: the user's cameras, grouped by department and connection type.
"""

from fastapi import APIRouter, HTTPException
from ..database.schema import get_db_connection
from ..database.camera_registry import hide_login

router = APIRouter(prefix="/api/vms", tags=["VMS Federation Middleware"])


@router.get("/clusters")
def list_vms_clusters():
    conn = get_db_connection()
    rows = conn.execute("""
        SELECT department, vms_adapter AS adapter_type, COUNT(*) AS camera_count,
               SUM(CASE WHEN status = 'ACTIVE' THEN 1 ELSE 0 END) AS active_count
        FROM cameras
        GROUP BY department, vms_adapter
        ORDER BY department, vms_adapter;
    """).fetchall()
    conn.close()

    clusters = [
        {
            **dict(r),
            "name": f"{r['department']} cameras",
            "status": "ONLINE" if r["active_count"] else "OFFLINE",
        }
        for r in rows
    ]
    return {"total": len(clusters), "clusters": clusters}


@router.get("/stream/{camera_id}")
def resolve_camera_stream(camera_id: str):
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM cameras WHERE camera_id = ?;", (camera_id,)).fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Camera not found in registry")

    return {
        "camera_id": camera_id,
        "name": row["name"],
        "adapter_type": row["vms_adapter"],
        "stream_uri": hide_login(row["stream_url"]),
        "resolution": row["resolution"],
        "fps": row["fps"],
        "status": row["status"]
    }
