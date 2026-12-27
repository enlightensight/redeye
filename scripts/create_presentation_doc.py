import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from pathlib import Path

doc = Document()

# Page Margins
for section in doc.sections:
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)

def set_cell_background(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))

# Title
title_p = doc.add_paragraph()
title_p.paragraph_format.space_before = Pt(0)
title_p.paragraph_format.space_after = Pt(2)
title_run = title_p.add_run('Red EYE — Gujarat State Police AI Surveillance Platform')
title_run.font.name = 'Calibri'
title_run.font.size = Pt(22)
title_run.font.bold = True
title_run.font.color.rgb = RGBColor(220, 38, 38) # Red EYE Crimson

# Subtitle
subtitle_p = doc.add_paragraph()
subtitle_p.paragraph_format.space_before = Pt(0)
subtitle_p.paragraph_format.space_after = Pt(12)
sub_run = subtitle_p.add_run('Tactical Command Center — Quick Presentation Cheat Sheet & One-Liner Guide')
sub_run.font.name = 'Calibri'
sub_run.font.size = Pt(12)
sub_run.font.italic = True
sub_run.font.color.rgb = RGBColor(71, 85, 105)

sections_data = [
    {
        'title': 'Image 1: Login Roles (Multi-Department RBAC)',
        'items': [
            ('Police Admin', 'Top brass master account with 100% full access to all 30 live cameras, AI suspect tracking, Gemini Copilot, and legal Section 65B court dossier export.'),
            ('Gujarat Police', 'Regional command room admin login giving full operational powers for live surveillance and suspect interception across police networks.'),
            ('Traffic Ops', 'Tailored for traffic branch officers to monitor junction cameras, run ANPR number-plate scans, and track speed violations.'),
            ('RTO Officer', 'Dedicated for checkposts to monitor toll gates, verify VAHAN vehicle registrations, and check transport permits.')
        ]
    },
    {
        'title': 'Image 2: Map Overlays & Top Header KPIs',
        'items': [
            ('Show Traffic Density', 'Overlays a live congestion heatmap across Ahmedabad junctions showing green, yellow, or red based on vehicle traffic volume.'),
            ('CAMERAS (30 / 80,000)', 'Shows that 30 Sentinel nodes are active in this Ahmedabad POC towards Gujarat\'s 80,000 statewide camera target.'),
            ('CONNECTED DEPTS (13 / 26)', '13 Gujarat state government departments are already integrated into this unified feed out of 26 total departments.'),
            ('ANPR READS TODAY', 'Real-time counter tracking total vehicle license plates read and indexed today.'),
            ('SYSTEM STATUS: OPTIMAL', 'Confirms all backend AI pipelines, RTSP video streams, and database services are running healthy with zero frame drops and sub-50ms latency.')
        ]
    },
    {
        'title': 'Image 3: Suspect Trajectory Tactical Actions (Wanted Fortuner GJ01AB1234)',
        'items': [
            ('AI Tactical Brief (Gemini 2.5)', 'Uses Google Gemini 2.5 to generate an instant intelligence summary of the suspect\'s escape route and vehicle profile.'),
            ('Play Timeline Replay', 'Plays an animated GIS route video showing how the suspect car travelled across all cameras chronologically.'),
            ('Roadblock Intercept', 'Predicts which junction the suspect will reach in the next 5–8 minutes and suggests PCR van barricade locations.'),
            ('Convoy Analysis', 'Automatically checks if any companion or escort vehicle is moving in syndicate formation with the suspect.'),
            ('Sec 65B Dossier', 'Downloads an official, court-admissible electronic evidence certificate with SHA-256 digital hashes and chain of custody.'),
            ('APB Poster', 'Generates a ready-to-print \"WANTED\" alert bulletin with the car photo and FIR details for patrol teams.'),
            ('CSV Ledger', 'Exports the complete camera sighting timeline with speeds and coordinates into an Excel file for official chargesheeting.')
        ]
    },
    {
        'title': 'Image 4: Multi-Vendor VMS Federation Matrix (Model 3)',
        'items': [
            ('What this page is about', 'Unifies heterogeneous departmental CCTV systems (Police Hikvision, Smart City Honeywell, RTO streams, Forest Dahua) into one single platform without replacing existing hardware.')
        ]
    },
    {
        'title': 'Image 5: Real-Time AI Crime & Emergency Sentry Controls',
        'items': [
            ('Sweep All 30 Feeds Now', 'Forces an instant on-demand AI scan across all 30 cameras simultaneously to detect brawls, weapons, or road accidents.'),
            ('Sentry Patrol: ACTIVE', 'Shows that the AI is continuously scanning all video feeds in the background every 20 seconds without human supervision.'),
            ('Detection Parameters', 'Opens the sensitivity settings where officers can fine-tune confidence thresholds for weapon, fight, and accident alerts.'),
            ('Test Incident on Camera', 'Injects a simulated crime event on any camera to demonstrate real-time sirens and alert popups.'),
            ('Refresh / Clear Feed', 'Updates the live audit counters or wipes the alert feed clean for the next monitoring shift.')
        ]
    },
    {
        'title': 'Image 6: Live Surveillance Wall (Live Video & Real-Time Telemetry)',
        'items': [
            ('What this page does', 'Streams live 1080p camera feeds with real-time ANPR plate recognition HUD and deep multimodal AI scene analysis (detecting vehicle models and subject clothing) directly on screen.')
        ]
    }
]

for sec in sections_data:
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(14)
    h.paragraph_format.space_after = Pt(4)
    hrun = h.add_run(sec['title'])
    hrun.font.name = 'Calibri'
    hrun.font.size = Pt(13)
    hrun.font.bold = True
    hrun.font.color.rgb = RGBColor(30, 58, 138) # Dark Navy Blue
    
    table = doc.add_table(rows=0, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    widths = [Inches(2.3), Inches(4.6)]
    
    for label, desc in sec['items']:
        row = table.add_row()
        row.cells[0].width = widths[0]
        row.cells[1].width = widths[1]
        
        set_cell_background(row.cells[0], 'F1F5F9')
        set_cell_background(row.cells[1], 'FFFFFF')
        
        p0 = row.cells[0].paragraphs[0]
        p0.paragraph_format.space_before = Pt(4)
        p0.paragraph_format.space_after = Pt(4)
        r0 = p0.add_run(label)
        r0.font.name = 'Calibri'
        r0.font.bold = True
        r0.font.size = Pt(10)
        r0.font.color.rgb = RGBColor(15, 23, 42)
        
        p1 = row.cells[1].paragraphs[0]
        p1.paragraph_format.space_before = Pt(4)
        p1.paragraph_format.space_after = Pt(4)
        r1 = p1.add_run(desc)
        r1.font.name = 'Calibri'
        r1.font.size = Pt(10)
        r1.font.color.rgb = RGBColor(51, 65, 85)

# Save file to project directory
path1 = Path('c:/projects/redeye_poc/redeye_poc/RedEYE_Presentation_Guide_OneLiners.docx')
doc.save(str(path1))
print('Saved to:', path1)

# Also save to Interview directory if exists
path2 = Path('c:/projects/Interview/RedEYE_Presentation_Guide_OneLiners.docx')
if path2.parent.exists():
    doc.save(str(path2))
    print('Saved to:', path2)
