# ==========================================
# XARA Observation Engine Project Generator
# ==========================================

$folders = @(
    "core",
    "core\camera",
    "core\event_engine",
    "core\config",
    "core\utils",

    "phases",

    "phases\phase_01_detection",
    "phases\phase_01_detection\models",

    "phases\phase_02_tracking",

    "phases\phase_03_zone_engine",

    "phases\phase_04_depth",

    "phases\phase_05_face_detection",

    "phases\phase_06_age_gender",

    "phases\phase_07_gaze",

    "phases\phase_08_emotion",

    "phases\phase_09_pose",

    "phases\phase_10_activity",

    "backend_contracts",
    "backend_contracts\schemas",
    "backend_contracts\event_payloads",

    "logs"
)

foreach ($folder in $folders) {
    New-Item -ItemType Directory -Force -Path $folder | Out-Null
}

$files = @(
    "main.py",

    "requirements.txt",

    "core\camera\realsense_manager.py",

    "core\event_engine\event_dispatcher.py",
    "core\event_engine\event_registry.py",
    "core\event_engine\event_models.py",

    "core\config\settings.py",
    "core\config\zones.json",

    "phases\phase_01_detection\detector.py",
    "phases\phase_01_detection\model_loader.py",
    "phases\phase_01_detection\run.py",

    "phases\phase_02_tracking\tracker.py",
    "phases\phase_02_tracking\run.py",

    "phases\phase_03_zone_engine\zone_manager.py",
    "phases\phase_03_zone_engine\run.py",

    "phases\phase_04_depth\distance_engine.py",
    "phases\phase_04_depth\run.py",

    "phases\phase_05_face_detection\retinaface_engine.py",
    "phases\phase_05_face_detection\run.py",

    "phases\phase_06_age_gender\mivolo_engine.py",
    "phases\phase_06_age_gender\run.py",

    "phases\phase_07_gaze\l2cs_engine.py",
    "phases\phase_07_gaze\run.py",

    "phases\phase_08_emotion\emotion_engine.py",
    "phases\phase_08_emotion\run.py",

    "phases\phase_09_pose\rtmpose_engine.py",
    "phases\phase_09_pose\run.py",

    "phases\phase_10_activity\mmaction_engine.py",
    "phases\phase_10_activity\run.py"
)

foreach ($file in $files) {

    if (!(Test-Path $file)) {

        New-Item `
            -ItemType File `
            -Path $file `
            -Force | Out-Null
    }
}

Write-Host ""
Write-Host "================================="
Write-Host "XARA Project Structure Created"
Write-Host "================================="