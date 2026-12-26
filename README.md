# D455 Camera Viewer — Starter Project

A first desktop application for Intel RealSense D455. It displays RGB, colorized depth and infrared streams, plus a median distance estimate from a small central region.

## Important scope

This is the **first camera-viewer prototype**, not the complete six-test platform yet. It does not implement obstacle detection, 3D measurement, navigation, VIO or SLAM.

## Hardware

- Intel RealSense D455
- Direct USB 3.x connection recommended
- Close Intel RealSense Viewer and other applications using the camera before starting this app.

## Windows development

1. Install 64-bit Python 3.10 or 3.11 (recommended starting versions).
2. Install VS Code.
3. Extract this ZIP.
4. Open the extracted folder in VS Code.
5. Open a terminal in the project folder.
6. Run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

If PowerShell blocks activation, use this for the current terminal only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Or run `run_windows.bat`.

### RealSense on Windows

Install the Intel RealSense SDK 2.0 for Windows from the official Intel RealSense/librealsense releases if you need the SDK tools and driver/runtime components. The Python `pyrealsense2` wheel is installed through `requirements.txt`. Reboot or reconnect the camera if Windows does not detect it.

## Ubuntu Linux execution

Use Ubuntu 22.04 or 24.04 on a supported 64-bit system. Python 3.10/3.11 is a good starting point; verify that a matching `pyrealsense2` wheel is available for your Python version.

Install basic system packages:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git libgl1 libglib2.0-0
```

Extract the project, open a terminal in the project folder, then run:

```bash
chmod +x run_linux.sh
./run_linux.sh
```

### Linux RealSense SDK and camera permissions

The Python package and the system RealSense SDK/udev rules are related but not identical. If the camera is not detected or permission is denied, install the matching librealsense 2.0 SDK and udev rules for your exact Ubuntu release using Intel's official librealsense installation instructions. Reconnect the D455 after installing udev rules.

Official project: https://github.com/IntelRealSense/librealsense

Do not blindly mix Ubuntu repository packages, Intel packages and pip packages from different versions. Keep the SDK and Python binding compatible.

## What the app shows

- RGB stream
- Colorized depth stream
- Infrared stream 1 (if enabled/supported)
- Approximate median distance in a central 40x40 pixel region
- Estimated frame rate

The distance is a basic central-region estimate, not a certified measurement. Invalid zero-depth pixels are excluded.

## Troubleshooting

- **No module named pyrealsense2:** install dependencies in the active virtual environment; check Python version and wheel availability.
- **No device detected:** check USB 3 cable/port, camera power, permissions and SDK installation.
- **Stream profile error:** close other camera applications; check supported profiles using RealSense Viewer.
- **GUI opens but no video:** check terminal output and camera connection.
- **Linux permission error:** install official librealsense udev rules for your distribution and reconnect the camera.

## Project structure

```text
D455_Camera_Viewer_Starter/
├── main.py
├── camera/                 # Reserved for later camera services
├── gui/
│   └── main_window.py
├── workers/
│   └── camera_worker.py
├── processing/             # Reserved for later processing modules
├── requirements.txt
├── run_windows.bat
└── run_linux.sh
```

## Next development milestones

1. Validate this viewer on the physical D455.
2. Add camera settings and stream configuration.
3. Build proximity detection as a separate module.
4. Add obstacle detection and 3D measurement.
5. Add VIO, SLAM/recognition and navigation after hardware and compute validation.
