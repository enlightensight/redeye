/**
 * Tactical Operations Module:
 * - Voice-Activated Tactical Radio AI Command
 * - Convoy & Syndicate Vehicle Association Matrix
 * - Predictive Police Roadblock & Geofence Interception Grid
 * - Tamper-Evident SHA-256 Forensic Dossier Export (Section 65B Admissibility)
 */

document.addEventListener("DOMContentLoaded", () => {
    initVoiceCommander();
    initConvoyDetector();
    initInterceptionPlanner();
    initForensicDossierExport();
    initTimelineReplay();
});

window.initTacticalOps = function() {
    initConvoyDetector();
    initInterceptionPlanner();
    initForensicDossierExport();
    initTimelineReplay();
};

// ─────────────────────────────────────────────────────────────
// 1. VOICE-ACTIVATED AI RADIO COMMAND
// ─────────────────────────────────────────────────────────────
function initVoiceCommander() {
    const btnVoice = document.getElementById("btn-voice-command");
    const voiceLabel = document.getElementById("voice-btn-label");
    const searchInput = document.getElementById("universal-search-input");
    const btnExec = document.getElementById("btn-run-universal-search");

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        if (btnVoice) {
            btnVoice.title = "Speech Recognition not supported in this browser.";
            btnVoice.addEventListener("click", () => {
                const simulated = prompt("Enter spoken police radio command (e.g. 'Find white Fortuner on Gandhinagar Highway'):");
                if (simulated) processVoiceSpokenText(simulated);
            });
        }
        return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.lang = "en-IN";
    recognition.interimResults = false;

    let isListening = false;

    if (btnVoice) {
        btnVoice.addEventListener("click", () => {
            if (isListening) {
                recognition.stop();
            } else {
                try {
                    recognition.start();
                    isListening = true;
                    btnVoice.classList.add("recording");
                    if (voiceLabel) voiceLabel.textContent = "Listening...";
                } catch (e) {
                    console.error("Speech start error:", e);
                }
            }
        });
    }

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        if (searchInput) searchInput.value = transcript;
        processVoiceSpokenText(transcript);
    };

    recognition.onerror = (event) => {
        console.warn("Speech recognition error:", event.error);
        isListening = false;
        if (btnVoice) btnVoice.classList.remove("recording");
        if (voiceLabel) voiceLabel.textContent = "Voice AI";
    };

    recognition.onend = () => {
        isListening = false;
        if (btnVoice) btnVoice.classList.remove("recording");
        if (voiceLabel) voiceLabel.textContent = "Voice AI";
    };
}

async function processVoiceSpokenText(text) {
    const searchInput = document.getElementById("universal-search-input");
    const btnExec = document.getElementById("btn-run-universal-search");

    try {
        const resp = await fetch("/api/tactical/voice-command", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ spoken_text: text })
        });
        const data = await resp.json();

        if (searchInput && data.target_query) {
            searchInput.value = data.target_query;
        }

        // Show brief audio confirmation via browser speech synthesis
        if ('speechSynthesis' in window && data.radio_response) {
            const utter = new SpeechSynthesisUtterance(data.radio_response);
            utter.rate = 1.05;
            utter.pitch = 0.95;
            window.speechSynthesis.speak(utter);
        }

        if (btnExec) btnExec.click();
    } catch (e) {
        if (btnExec) btnExec.click();
    }
}

// ─────────────────────────────────────────────────────────────
// 2. CONVOY & SYNDICATE DETECTION
// ─────────────────────────────────────────────────────────────
function initConvoyDetector() {
    const btnConvoy = document.getElementById("btn-detect-convoy");
    const panel = document.getElementById("convoy-analysis-panel");

    if (!btnConvoy || !panel) return;

    btnConvoy.addEventListener("click", async () => {
        const isShown = panel.style.display === "block";
        panel.style.display = isShown ? "none" : "block";

        if (!isShown) {
            panel.scrollIntoView({ behavior: "smooth" });
            const grid = document.getElementById("convoy-cards-grid");
            grid.innerHTML = `<div style="color:#ffd600; padding:10px;"><i class="fa-solid fa-spinner fa-spin"></i> Analyzing co-traveling vehicle graph...</div>`;

            try {
                const resp = await fetch("/api/tactical/convoy/GJ01AB1234");
                const data = await resp.json();
                renderConvoyGrid(data);
            } catch (err) {
                grid.innerHTML = `<div style="color:#ff1744;">Failed to load convoy data: ${err.message}</div>`;
            }
        }
    });
}

function renderConvoyGrid(data) {
    const grid = document.getElementById("convoy-cards-grid");
    const vehicles = data.detected_convoy_vehicles || [];

    grid.innerHTML = "";

    if (vehicles.length === 0) {
        grid.innerHTML = `<div style="color:#8b9bb4; font-size:12px; padding:10px;">No co-traveling convoy vehicles detected for this vehicle.</div>`;
        return;
    }

    vehicles.forEach(v => {
        const div = document.createElement("div");
        div.className = "convoy-card";
        div.style.cssText = `background: #1e293b; border: 1px solid ${v.color_code || '#ffd600'}; border-radius: 6px; padding: 12px;`;
        div.innerHTML = `
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                <span class="convoy-plate" style="font-family:monospace; font-weight:bold; color:#ffd600; font-size:13px;">${v.escort_plate || v.plate_number}</span>
                <span class="convoy-score" style="color:#00ff9d; font-size:12px; font-weight:bold;">Confidence: ${(v.convoy_confidence * 100).toFixed(0)}%</span>
            </div>
            <div style="font-size:12px; color:#fff; font-weight:600; margin-bottom:4px;">${v.vehicle_model} (${v.color})</div>
            <div style="font-size:11px; color:#8b9bb4; margin-bottom:4px;">Driver / Owner: ${v.owner}</div>
            <div style="font-size:10px; color:#ffd600; background:#ffd60011; padding:3px 6px; border-radius:3px; border:1px solid #ffd60033; margin-bottom:6px;">
                ⏱️ Co-travel: ${v.consecutive_co_sightings} Consecutive Checkpoints | Time Delta: ${v.avg_delta_seconds}s
            </div>
            <div style="font-size:11px; color:#ff1744; font-weight:bold;">Role: ${v.tactical_role}</div>
        `;
        grid.appendChild(div);
    });
}

// ─────────────────────────────────────────────────────────────
// 3. PREDICTIVE ROADBLOCK & GEOFENCE INTERCEPTION
// ─────────────────────────────────────────────────────────────
function initInterceptionPlanner() {
    const btnRoadblock = document.getElementById("btn-open-interception-modal");
    const panel = document.getElementById("interception-planner-panel");

    if (!btnRoadblock || !panel) return;

    btnRoadblock.addEventListener("click", async () => {
        const isShown = panel.style.display === "block";
        panel.style.display = isShown ? "none" : "block";

        if (!isShown) {
            panel.scrollIntoView({ behavior: "smooth" });
            const grid = document.getElementById("interception-checkpoints-grid");
            grid.innerHTML = `<div style="color:#ff1744; padding:10px;"><i class="fa-solid fa-spinner fa-spin"></i> Calculating downstream escape cone & roadblock ETAs...</div>`;

            try {
                const targetPlate = window.currentTargetPlate || (window.lastTrajectoryData ? window.lastTrajectoryData.plate_number : "GJ01AB1234");
                const waypoints = (window.lastTrajectoryData && window.lastTrajectoryData.waypoints) ? window.lastTrajectoryData.waypoints : [];
                const lastCam = waypoints.length > 0 ? waypoints[waypoints.length - 1].camera_id : "CAM-003";
                const lastSpeed = waypoints.length > 0 ? waypoints[waypoints.length - 1].speed_kmh : 64.0;

                const resp = await fetch("/api/tactical/predict-interception", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ plate_number: targetPlate, current_speed_kmh: lastSpeed, last_camera_id: lastCam })
                });
                const data = await resp.json();
                renderInterceptionGrid(data);
            } catch (err) {
                grid.innerHTML = `<div style="color:#ff1744;">Failed to load interception plan: ${err.message}</div>`;
            }
        }
    });
}

function renderInterceptionGrid(data) {
    const grid = document.getElementById("interception-checkpoints-grid");
    const checkpoints = data.checkpoints || [];

    grid.innerHTML = "";

    if (checkpoints.length === 0) {
        grid.innerHTML = `<div style="color:#8b9bb4; font-size:12px; padding:10px;">No downstream roadblock choke points found in current corridor heading.</div>`;
        return;
    }

    checkpoints.forEach(cp => {
        const div = document.createElement("div");
        div.className = "interception-card";
        div.innerHTML = `
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                <span style="font-weight:bold; color:#00d2ff; font-size:13px;">${cp.camera_name}</span>
                <span class="badge badge-danger">Choke Probability: ${(cp.choke_probability * 100).toFixed(0)}%</span>
            </div>
            <div style="font-size:11px; color:#8b9bb4; margin-bottom:4px;">${cp.city} (${cp.camera_id}) • Distance: ${cp.distance_km} km</div>
            <div style="display:flex; gap:8px; margin:8px 0; font-size:11px;">
                <div style="background:#ff174422; color:#ff1744; border:1px solid #ff1744; padding:3px 8px; border-radius:4px; font-weight:bold;">
                    🚨 Suspect ETA: ${cp.estimated_suspect_arrival_min} mins
                </div>
                <div style="background:#00ff9d22; color:#00ff9d; border:1px solid #00ff9d; padding:3px 8px; border-radius:4px; font-weight:bold;">
                    🚔 Intercept ETA: ${cp.recommended_roadblock_deployment_time_min} mins
                </div>
            </div>
            <div style="font-size:11px; color:#ffd600; font-weight:600;">Recommended Action: ${cp.recommended_tactical_action}</div>
        `;
        grid.appendChild(div);
    });
}

// ─────────────────────────────────────────────────────────────
// 4. TAMPER-EVIDENT FORENSIC DOSSIER EXPORT (SEC 65B SHA-256)
// ─────────────────────────────────────────────────────────────
function initForensicDossierExport() {
    const btnDossier = document.getElementById("btn-export-dossier");
    if (!btnDossier) return;

    btnDossier.addEventListener("click", async () => {
        try {
            btnDossier.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Generating Hash...`;
            const targetPlate = window.currentTargetPlate || (window.lastTrajectoryData ? window.lastTrajectoryData.plate_number : "GJ01AB1234");
            const resp = await fetch(`/api/tactical/forensic-dossier/${targetPlate}`);
            const dossier = await resp.json();

            btnDossier.innerHTML = `<i class="fa-solid fa-file-shield text-cyan"></i> Sec 65B Dossier`;

            // Trigger JSON download with cryptographic hash
            const blob = new Blob([JSON.stringify(dossier, null, 2)], { type: "application/json" });
            const url = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = `GJ_POLICE_DOSSIER_${dossier.target_plate}_${dossier.dossier_id}.json`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);

            alert(`📜 SECTION 65B LEGAL DOSSIER GENERATED:\n\nDossier ID: ${dossier.dossier_id}\nSHA-256 Digital Signature:\n${dossier.digital_signature_sha256}\n\nDownloaded to your computer for court submission.`);
        } catch (err) {
            btnDossier.innerHTML = `<i class="fa-solid fa-file-shield text-cyan"></i> Sec 65B Dossier`;
            alert("Failed to export dossier: " + err.message);
        }
    });
}

// ─────────────────────────────────────────────────────────────
// 5. TIMELINE ANIMATION & STEP-BY-STEP MAP REPLAY
// ─────────────────────────────────────────────────────────────
let replayAnimationInterval = null;
let replayMarker = null;

function initTimelineReplay() {
    const btnPlay = document.getElementById("btn-play-animation");
    if (!btnPlay) return;

    btnPlay.onclick = () => {
        playTimelineAnimation();
    };
}

function playTimelineAnimation() {
    const btnPlay = document.getElementById("btn-play-animation");
    const data = window.lastTrajectoryData;
    if (!data || !data.waypoints || data.waypoints.length === 0) {
        alert("Please track a vehicle route first (e.g. GJ01AB1234).");
        return;
    }

    const waypoints = data.waypoints;
    const map = window.trajectoryMap;
    if (!map) return;

    // Toggle: if currently running, cancel it
    if (replayAnimationInterval) {
        clearInterval(replayAnimationInterval);
        replayAnimationInterval = null;
        if (replayMarker && map.hasLayer(replayMarker)) {
            map.removeLayer(replayMarker);
            replayMarker = null;
        }
        if (btnPlay) btnPlay.innerHTML = `<i class="fa-solid fa-play"></i> Play Timeline Replay`;
        return;
    }

    let currentIndex = 0;
    if (btnPlay) btnPlay.innerHTML = `<i class="fa-solid fa-pause"></i> Replaying Stop 1 / ${waypoints.length}...`;

    // Ensure Leaflet DivIcon for moving suspect vehicle
    const carIcon = L.divIcon({
        className: 'moving-suspect-marker',
        html: `<div style="
            width: 38px; height: 38px;
            background: #00d2ff;
            border: 3px solid #ffffff;
            border-radius: 50%;
            display: flex; align-items: center; justify-content: center;
            box-shadow: 0 0 18px #00d2ff, inset 0 0 8px rgba(0,0,0,0.5);
            color: #0f172a; font-size: 16px;
        "><i class="fa-solid fa-car"></i></div>`,
        iconSize: [38, 38],
        iconAnchor: [19, 19]
    });

    if (replayMarker && map.hasLayer(replayMarker)) {
        map.removeLayer(replayMarker);
    }
    replayMarker = L.marker([waypoints[0].lat, waypoints[0].lng], { icon: carIcon, zIndexOffset: 1000 }).addTo(map);

    function stepToWaypoint(idx) {
        const wp = waypoints[idx];
        if (!wp) return;

        replayMarker.setLatLng([wp.lat, wp.lng]);
        replayMarker.bindPopup(`
            <div style="font-size:12px; line-height:1.5; color:#0f172a;">
                <strong style="color:#dc2626;">Stop #${idx + 1}: ${wp.camera_id}</strong><br>
                <strong>${wp.camera_name}</strong><br>
                Transit Speed: <span style="color:#059669; font-weight:bold;">${wp.speed_kmh} km/h</span><br>
                Timestamp: <span>${wp.timestamp}</span>
            </div>
        `).openPopup();

        map.panTo([wp.lat, wp.lng], { animate: true, duration: 0.6 });

        // Highlight the timeline stop card on the left panel
        const stepper = document.getElementById("trajectory-stepper");
        if (stepper) {
            const cards = stepper.querySelectorAll(".timeline-card");
            cards.forEach((c, cIdx) => {
                if (cIdx === idx) {
                    c.style.borderColor = "#00d2ff";
                    c.style.background = "#1e293b";
                    c.style.boxShadow = "0 0 15px rgba(0,210,255,0.4)";
                    c.scrollIntoView({ behavior: "smooth", block: "nearest" });
                } else {
                    c.style.borderColor = "var(--border-color)";
                    c.style.background = "var(--bg-card)";
                    c.style.boxShadow = "none";
                }
            });
        }

        if (btnPlay) btnPlay.innerHTML = `<i class="fa-solid fa-pause"></i> Replaying Stop ${idx + 1} / ${waypoints.length}...`;
    }

    stepToWaypoint(0);

    replayAnimationInterval = setInterval(() => {
        currentIndex++;
        if (currentIndex >= waypoints.length) {
            clearInterval(replayAnimationInterval);
            replayAnimationInterval = null;
            if (btnPlay) btnPlay.innerHTML = `<i class="fa-solid fa-rotate-left"></i> Replay Again`;
            return;
        }
        stepToWaypoint(currentIndex);
    }, 1500);
}
