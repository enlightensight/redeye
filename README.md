# Red EYE

A prototype command center for traffic cameras. It reads RTSP video, detects vehicles and people, reads Indian number plates, and shows cameras, sightings and vehicle routes on a map. Everything can run on your own machine, without cloud services.

It was built for a hackathon on statewide CCTV in Gujarat, India. You may also see its earlier name, PhantomEye, in the code.

> **Not an official product.** This is an independent prototype. It is not affiliated with, endorsed by or used by Gujarat Police or any government department. The suspects, owners, case numbers and vehicle records in it are made-up demo data, and the VAHAN and eGujCop screens are simulations, not real connections.

## Features

- **Camera map** with location, direction and field of view. Add cameras by hand or by CSV
- **Live wall** showing one or four cameras with detection boxes
- **Number plate reading** with a review queue for uncertain reads
- **Route tracking**: a vehicle's sightings over time, with replay, convoy detection and interception planning
- **Search** by plate, description or photo
- **Scene descriptions** from a local Florence-2 model, or Google Gemini if you add a key
- **Roles and audit log** for different departments

## Run it

You need Python 3.10 to 3.12. An NVIDIA GPU is optional but makes detection much faster.

```bash
git clone https://github.com/enlightensight/Redeye.git
cd Redeye
python -m venv venv
source venv/bin/activate        # Windows: .\venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # Windows: copy .env.example .env
python run_poc.py --host 127.0.0.1
```

Open http://localhost:8000 and sign in as `police_admin`. Set the passwords in `.env`. If you leave one empty, the server prints a random password when it starts.

The first start creates a database with demo cameras and sightings. Florence-2 (about 900 MB) downloads the first time it is used. For HTTPS with a self-signed certificate, add `--ssl`.

### Try it

Search for one of the demo plates in the tracking tab: `GJ01AB1234`, `GJ27AX9999` or `GJ18ZZ7777`.

### Connect video

No video or camera access is included. Either:

- **Use your own RTSP server:** set `RTSP_IP`, `RTSP_USERNAME` and `RTSP_PASSWORD` in `.env`. Streams are read from `rtsp://<RTSP_IP>:8554/stream/cam01`, `cam02` and so on.
- **Use a video file:** in `backend/config.py`, set `ENABLE_TEST_CAMERA_VIDEO = True` and `TEST_VIDEO_PATH`, then open camera `CAM-031`.

Only connect cameras you are authorized to use.

## Project layout

| Path | What it is |
|---|---|
| `backend/` | FastAPI server, login, database, camera adapters |
| `core_ai/` | Detection, plate reading, tracking, search, vision models |
| `frontend/` | Dashboard (plain JavaScript, Leaflet map) |
| `models/`, `yolo26s.pt` | YOLO weights for plates and for vehicles and people |
| `scripts/` | Development helpers. Several have hard-coded local paths |
| `reviews/` | AI-generated review notes from development. They are not real reviews or certifications by any person or organization |

More detail is in [ARCHITECTURE_AND_FEATURES_REPORT.md](ARCHITECTURE_AND_FEATURES_REPORT.md), written for the hackathon. Its scale and performance figures are the author's own estimates.

## Before you put this on a network

This is a prototype with known security gaps. Keep it on `127.0.0.1` until they are fixed:

- A fixed API key (`DEV_POC_TOKEN`, in `backend/app.py` and the frontend) gives access to the API without a login.
- The `data/` folder, including the database, is served at `/data` without a login.
- `run_poc.py` listens on all network interfaces unless you pass `--host 127.0.0.1`.

## Responsible use

Tracking people and vehicles is regulated in most countries. Before using this with real footage, make sure you have a legal basis, limit who can see the data and how long you keep it, and have a person confirm every match. Plate readers and vision models make mistakes and must not be the only reason for acting against anyone.

## License

[AGPL-3.0](LICENSE). You can use this commercially. If you distribute it, or let people use a modified version over a network, you must offer them your complete source code under the same license.

It is AGPL because it is built on [Ultralytics YOLO](https://github.com/ultralytics/ultralytics), including the bundled model weights. Making a closed-source product would require a commercial license from Ultralytics as well as permission from this project's author.
