"""
Camera Registry Router (Model 1: Central CCTV Registry & GIS Mapping)
Provides clean operational status:
- ACTIVE (Camera working and operational)
- DEACTIVE (Camera link disconnected / blocked view / offline)
"""

import csv
import io
import json
import re
import time
from typing import Optional
from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel
from core_ai.indexer import _CACHE_LOCK, _OFFLINE_RTSP_CAMS
from ..database.schema import get_db_connection

router = APIRouter(prefix="/api/cameras", tags=["Central CCTV Registry"])


class CameraManualCreate(BaseModel):
    camera_id: Optional[str] = None
    camera_number: Optional[str] = None
    name: Optional[str] = None
    location_name: Optional[str] = None
    latitude: float
    longitude: float
    department: Optional[str] = "Home Department (Police / CSITMS)"
    vms_vendor: Optional[str] = "Generic ONVIF"
    city: Optional[str] = "Gandhinagar"
    district: Optional[str] = None
    status: Optional[str] = "ACTIVE"
    stream_url: Optional[str] = None
    heading_angle: Optional[float] = 0.0
    fov_angle: Optional[float] = 70.0
    coverage_radius: Optional[float] = 80.0
    resolution: Optional[str] = "1920x1080"
    fps: Optional[int] = 25
    vms_adapter: Optional[str] = "rtsp"


class CameraLocationUpdate(BaseModel):
    latitude: float
    longitude: float


@router.get("")
def list_cameras(
    department: Optional[str] = None,
    city: Optional[str] = None,
    status: Optional[str] = None,
):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM cameras WHERE 1=1"
    params = []

    if department:
        query += " AND department = ?"
        params.append(department)
    if city:
        query += " AND city = ?"
        params.append(city)

    query += " ORDER BY camera_id ASC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    result = []
    for r in rows:
        d = dict(r)
        d["tags"] = json.loads(d["tags"]) if d.get("tags") else []

        # Clean binary status: ACTIVE vs DEACTIVE
        is_active = d.get("status") == "ACTIVE"
        d["operational_status"] = "ACTIVE" if is_active else "DEACTIVE"
        d["status_label"] = "ACTIVE" if is_active else "DEACTIVE"
        d["color_code"] = "#00e676" if is_active else "#ff1744"

        if status and d["operational_status"] != status:
            continue

        result.append(d)

    return {"total": len(result), "cameras": result}


@router.get("/departments")
def get_department_counts():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT department, COUNT(*) as camera_count,
               SUM(CASE WHEN status='ACTIVE' THEN 1 ELSE 0 END) as active_count
        FROM cameras
        GROUP BY department
        ORDER BY camera_count DESC;
    """)
    rows = cursor.fetchall()
    conn.close()
    return {"departments": [dict(r) for r in rows]}


@router.get("/realtime_status")
def get_realtime_status():
    """Returns a list of cameras currently known to be offline by the AI backend."""
    now = time.time()
    offline_cams = []

    with _CACHE_LOCK:
        for cid, ts in _OFFLINE_RTSP_CAMS.items():
            # The backend caches offline state for 60 seconds
            if (now - ts) < 60.0:
                offline_cams.append(cid)

    return {"offline_cameras": offline_cams}


@router.put("/{camera_id}/location")
def update_camera_location(camera_id: str, data: CameraLocationUpdate):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE cameras SET latitude = ?, longitude = ? WHERE camera_id = ?",
        (data.latitude, data.longitude, camera_id),
    )
    conn.commit()
    rows_affected = cursor.rowcount
    conn.close()

    if rows_affected == 0:
        raise HTTPException(status_code=404, detail="Camera not found")

    return {"success": True, "message": "Location updated successfully"}


@router.post("")
@router.post("/")
@router.post("/manual")
def create_camera_manually(data: CameraManualCreate):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Determine Camera ID / Number
    raw_id = (data.camera_id or data.camera_number or "").strip()
    if raw_id:
        if raw_id.isdigit():
            cam_id = f"CAM-{int(raw_id):03d}"
        elif re.match(r"^\d+$", raw_id):
            cam_id = f"CAM-{int(raw_id):03d}"
        elif not raw_id.upper().startswith("CAM-"):
            cam_id = f"CAM-{raw_id.upper()}"
        else:
            cam_id = raw_id.upper()
    else:
        # Auto-assign next CAM-XXX
        cursor.execute("SELECT camera_id FROM cameras WHERE camera_id LIKE 'CAM-%' ORDER BY camera_id DESC;")
        existing_ids = [r["camera_id"] for r in cursor.fetchall()]
        max_num = 0
        for eid in existing_ids:
            m = re.search(r"CAM-(\d+)", eid)
            if m:
                num = int(m.group(1))
                if num > max_num:
                    max_num = num
        cam_id = f"CAM-{max_num + 1:03d}"

    # Name and Location
    loc_name = (data.location_name or data.name or f"Node {cam_id}").strip()
    cam_name = (data.name or data.location_name or loc_name).strip()

    # City and District
    city = (data.city or "Gandhinagar").strip()
    district = (data.district or f"{city} District").strip()

    # Stream URL
    stream_url = (data.stream_url or "").strip()
    if not stream_url:
        stream_id = cam_id.lower().replace("-", "")
        stream_url = f"rtsp://127.0.0.1:8554/live/{stream_id}"

    department = (data.department or "Home Department (Police / CSITMS)").strip()
    vms_vendor = (data.vms_vendor or "Generic ONVIF").strip()
    status = (data.status or "ACTIVE").strip().upper()
    vms_adapter = (data.vms_adapter or "rtsp").strip().lower()

    try:
        cursor.execute(
            """
            INSERT INTO cameras (
                camera_id, name, department, vms_vendor, location_name, city, district,
                latitude, longitude, heading_angle, fov_angle, coverage_radius,
                resolution, fps, stream_url, vms_adapter, status, last_heartbeat
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(camera_id) DO UPDATE SET
                name = excluded.name,
                department = excluded.department,
                vms_vendor = excluded.vms_vendor,
                location_name = excluded.location_name,
                city = excluded.city,
                district = excluded.district,
                latitude = excluded.latitude,
                longitude = excluded.longitude,
                heading_angle = excluded.heading_angle,
                fov_angle = excluded.fov_angle,
                coverage_radius = excluded.coverage_radius,
                resolution = excluded.resolution,
                fps = excluded.fps,
                stream_url = excluded.stream_url,
                vms_adapter = excluded.vms_adapter,
                status = excluded.status,
                last_heartbeat = CURRENT_TIMESTAMP;
        """,
            (
                cam_id,
                cam_name,
                department,
                vms_vendor,
                loc_name,
                city,
                district,
                float(data.latitude),
                float(data.longitude),
                float(data.heading_angle or 0.0),
                float(data.fov_angle or 70.0),
                float(data.coverage_radius or 80.0),
                data.resolution or "1920x1080",
                int(data.fps or 25),
                stream_url,
                vms_adapter,
                status,
            ),
        )
        conn.commit()

        # Fetch created row
        cursor.execute("SELECT * FROM cameras WHERE camera_id = ?", (cam_id,))
        created_row = dict(cursor.fetchone())
        conn.close()

        created_row["operational_status"] = created_row["status"]
        created_row["status_label"] = created_row["status"]
        created_row["color_code"] = "#00e676" if created_row["status"] == "ACTIVE" else "#ff1744"

        return {
            "success": True,
            "message": f"Camera {cam_id} ('{cam_name}') registered successfully!",
            "camera": created_row,
        }
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=500, detail=f"Failed to register camera: {str(e)}")


@router.post("/upload_csv")
async def upload_cameras_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")

    content = await file.read()
    try:
        decoded = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="Invalid file encoding. Please upload a UTF-8 CSV.")

    reader = csv.DictReader(io.StringIO(decoded))

    required_cols = {"camera_id", "name", "latitude", "longitude"}
    if not reader.fieldnames or not required_cols.issubset(set(reader.fieldnames)):
        raise HTTPException(
            status_code=400,
            detail=f"CSV must contain at least the following columns: {', '.join(required_cols)}",
        )

    conn = get_db_connection()
    cursor = conn.cursor()

    success_count = 0
    for row in reader:
        try:
            lat = float(row["latitude"])
            lng = float(row["longitude"])
            cam_id = row["camera_id"].strip()
            name = row["name"].strip()
            location_name = row.get("location_name", name).strip()
            department = row.get("department", "Home Department (Police / CSITMS)").strip()
            vms_vendor = row.get("vms_vendor", "Generic ONVIF").strip()
            city = row.get("city", "Gandhinagar").strip()
            district = row.get("district", f"{city} District").strip()
            status = row.get("status", "ACTIVE").strip().upper()
            stream_url = row.get("stream_url", "").strip()
            if not stream_url:
                stream_url = f"rtsp://127.0.0.1:8554/live/{cam_id.lower().replace('-', '')}"

            cursor.execute(
                """
                INSERT INTO cameras (
                    camera_id, name, department, vms_vendor, location_name, city, district, latitude, longitude, status, stream_url
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(camera_id) DO UPDATE SET
                    name = excluded.name,
                    department = excluded.department,
                    vms_vendor = excluded.vms_vendor,
                    location_name = excluded.location_name,
                    city = excluded.city,
                    district = excluded.district,
                    latitude = excluded.latitude,
                    longitude = excluded.longitude,
                    status = excluded.status,
                    stream_url = excluded.stream_url
            """,
                (cam_id, name, department, vms_vendor, location_name, city, district, lat, lng, status, stream_url),
            )
            success_count += 1
        except Exception as e:
            print(f"Error processing row {row}: {e}")

    conn.commit()
    conn.close()

    return {"success": True, "message": f"Successfully processed {success_count} cameras"}
