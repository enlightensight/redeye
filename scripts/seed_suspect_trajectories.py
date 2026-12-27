import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "phantomeye.db"

def seed_trajectories(db_path=None):
    path = db_path or DB_PATH
    conn = sqlite3.connect(str(path))
    cursor = conn.cursor()

    now = datetime.now()

    sightings = [
        # GJ01AB1234 - White Toyota Fortuner (Wanted FIR #402/2026) - ALL AHMEDABAD CORRIDOR
        ('ANPR-GJ01-01', 'CAM-004', (now - timedelta(minutes=20, seconds=0)).strftime('%Y-%m-%d %H:%M:%S'), 'GJ01AB1234', 0.97, 'SUV/Car', 'White', 'Northbound', 48.0, 'Ramesh Patel', 'Toyota Fortuner (7-Seater)', '🚨 WANTED IN eGujCop', 1, 'FIR #402/2026 (Crime Branch Gandhinagar)', '[200, 150, 480, 360]', '/static/evidence/cam04.jpg'),
        ('ANPR-GJ01-02', 'CAM-002', (now - timedelta(minutes=15, seconds=0)).strftime('%Y-%m-%d %H:%M:%S'), 'GJ01AB1234', 0.96, 'SUV/Car', 'White', 'Northbound', 52.0, 'Ramesh Patel', 'Toyota Fortuner (7-Seater)', '🚨 WANTED IN eGujCop', 1, 'FIR #402/2026 (Crime Branch Gandhinagar)', '[210, 160, 490, 370]', '/static/evidence/cam02.jpg'),
        ('ANPR-GJ01-03', 'CAM-001', (now - timedelta(minutes=12, seconds=0)).strftime('%Y-%m-%d %H:%M:%S'), 'GJ01AB1234', 0.98, 'SUV/Car', 'White', 'Northbound', 56.0, 'Ramesh Patel', 'Toyota Fortuner (7-Seater)', '🚨 WANTED IN eGujCop', 1, 'FIR #402/2026 (Crime Branch Gandhinagar)', '[220, 170, 500, 380]', '/static/evidence/cam01.jpg'),
        ('ANPR-GJ01-04', 'CAM-005', (now - timedelta(minutes=9, seconds=30)).strftime('%Y-%m-%d %H:%M:%S'), 'GJ01AB1234', 0.95, 'SUV/Car', 'White', 'Northbound', 58.0, 'Ramesh Patel', 'Toyota Fortuner (7-Seater)', '🚨 WANTED IN eGujCop', 1, 'FIR #402/2026 (Crime Branch Gandhinagar)', '[230, 180, 510, 390]', '/static/evidence/cam05.jpg'),
        ('ANPR-GJ01-05', 'CAM-016', (now - timedelta(minutes=9, seconds=0)).strftime('%Y-%m-%d %H:%M:%S'), 'GJ01AB1234', 0.96, 'SUV/Car', 'White', 'Northbound', 55.0, 'Ramesh Patel', 'Toyota Fortuner (7-Seater)', '🚨 WANTED IN eGujCop', 1, 'FIR #402/2026 (Crime Branch Gandhinagar)', '[240, 190, 520, 400]', '/static/evidence/cam05.jpg'),
        ('ANPR-GJ01-06', 'CAM-003', (now - timedelta(minutes=7, seconds=40)).strftime('%Y-%m-%d %H:%M:%S'), 'GJ01AB1234', 0.97, 'SUV/Car', 'White', 'Northbound', 62.0, 'Ramesh Patel', 'Toyota Fortuner (7-Seater)', '🚨 WANTED IN eGujCop', 1, 'FIR #402/2026 (Crime Branch Gandhinagar)', '[250, 200, 530, 410]', '/static/evidence/cam03.jpg'),

        # GJ27AX9999 - Black Mahindra Scorpio-N (Wanted FIR #189/2026) - ALL AHMEDABAD
        ('ANPR-GJ27-01', 'CAM-013', (now - timedelta(minutes=25)).strftime('%Y-%m-%d %H:%M:%S'), 'GJ27AX9999', 0.95, 'SUV/Car', 'Black', 'Northbound', 50.0, 'Vikram Thakor', 'Mahindra Scorpio-N (7-Seater)', '🚨 WANTED IN eGujCop', 1, 'FIR #189/2026 (Vehicle Theft Gang)', '[210, 160, 490, 370]', '/static/evidence/cam04.jpg'),
        ('ANPR-GJ27-02', 'CAM-014', (now - timedelta(minutes=22)).strftime('%Y-%m-%d %H:%M:%S'), 'GJ27AX9999', 0.94, 'SUV/Car', 'Black', 'Northbound', 54.0, 'Vikram Thakor', 'Mahindra Scorpio-N (7-Seater)', '🚨 WANTED IN eGujCop', 1, 'FIR #189/2026 (Vehicle Theft Gang)', '[220, 170, 500, 380]', '/static/evidence/cam02.jpg'),
        ('ANPR-GJ27-03', 'CAM-002', (now - timedelta(minutes=18)).strftime('%Y-%m-%d %H:%M:%S'), 'GJ27AX9999', 0.96, 'SUV/Car', 'Black', 'Northbound', 58.0, 'Vikram Thakor', 'Mahindra Scorpio-N (7-Seater)', '🚨 WANTED IN eGujCop', 1, 'FIR #189/2026 (Vehicle Theft Gang)', '[230, 180, 510, 390]', '/static/evidence/cam02.jpg'),
        ('ANPR-GJ27-04', 'CAM-001', (now - timedelta(minutes=14)).strftime('%Y-%m-%d %H:%M:%S'), 'GJ27AX9999', 0.97, 'SUV/Car', 'Black', 'Northbound', 60.0, 'Vikram Thakor', 'Mahindra Scorpio-N (7-Seater)', '🚨 WANTED IN eGujCop', 1, 'FIR #189/2026 (Vehicle Theft Gang)', '[240, 190, 520, 400]', '/static/evidence/cam01.jpg'),

        # GJ18ZZ7777 - Silver Maruti Suzuki Swift (Wanted FIR #77/2026) - ALL AHMEDABAD
        ('ANPR-GJ18-01', 'CAM-001', (now - timedelta(minutes=20)).strftime('%Y-%m-%d %H:%M:%S'), 'GJ18ZZ7777', 0.95, 'Sedan/Hatchback', 'Silver', 'Northbound', 45.0, 'Devang Shah', 'Maruti Suzuki Swift', '🚨 WANTED IN eGujCop', 1, 'FIR #77/2026 (Hit & Run Ahmedabad East)', '[210, 160, 490, 370]', '/static/evidence/cam01.jpg'),
        ('ANPR-GJ18-02', 'CAM-005', (now - timedelta(minutes=17)).strftime('%Y-%m-%d %H:%M:%S'), 'GJ18ZZ7777', 0.97, 'Sedan/Hatchback', 'Silver', 'Northbound', 52.0, 'Devang Shah', 'Maruti Suzuki Swift', '🚨 WANTED IN eGujCop', 1, 'FIR #77/2026 (Hit & Run Ahmedabad East)', '[220, 170, 500, 380]', '/static/evidence/cam05.jpg'),
        ('ANPR-GJ18-03', 'CAM-016', (now - timedelta(minutes=16, seconds=35)).strftime('%Y-%m-%d %H:%M:%S'), 'GJ18ZZ7777', 0.96, 'Sedan/Hatchback', 'Silver', 'Northbound', 54.0, 'Devang Shah', 'Maruti Suzuki Swift', '🚨 WANTED IN eGujCop', 1, 'FIR #77/2026 (Hit & Run Ahmedabad East)', '[230, 180, 510, 390]', '/static/evidence/cam05.jpg')
    ]

    for s in sightings:
        cursor.execute('''
        INSERT OR REPLACE INTO vehicle_anpr (
            anpr_id, camera_id, timestamp, plate_number, confidence, vehicle_type, vehicle_color,
            direction, speed_kmh, vahan_owner, vahan_model, vahan_status, is_flagged, fir_reference,
            bbox_json, snapshot_path
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        ''', s)

    conn.commit()
    conn.close()
    print(f"Successfully seeded {len(sightings)} authentic suspect sightings into vehicle_anpr!")

if __name__ == '__main__':
    seed_trajectories()
