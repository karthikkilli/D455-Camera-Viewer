# D455 Camera Viewer - Docker setup

This setup is intended for an **Ubuntu/Linux host with the Intel RealSense D455 connected**. It forwards the PySide6 GUI to the Ubuntu desktop and gives the container access to USB devices.

## 1. Put these files in your project root

Copy `Dockerfile`, `docker-compose.yml`, and `.dockerignore` into the same folder as `main.py` and `requirements.txt`.

Do not copy the Windows `.venv` folder.

Your `requirements.txt` should contain:

```text
PySide6>=6.6
numpy<2
opencv-python
pyrealsense2
```

## 2. Install Docker on Ubuntu

Follow the official instructions for your Ubuntu release:
https://docs.docker.com/engine/install/ubuntu/

Verify:

```bash
docker --version
docker compose version
```

## 3. Check the camera on the Ubuntu host

Connect the D455 to a USB 3 port and run:

```bash
lsusb
```

Install/configure Intel librealsense host-side udev rules and verify the camera using Intel's official instructions:
https://github.com/IntelRealSense/librealsense/blob/master/doc/installation.md

Docker does not replace host USB, kernel, udev, firmware, or SDK setup.

## 4. Allow GUI display

From a terminal in the logged-in Ubuntu desktop session:

```bash
xhost +local:docker
```

This is a convenient local-development setting. Revoke it after testing with:

```bash
xhost -local:docker
```

## 5. Build and run

In the project root (where `Dockerfile` and `main.py` are located):

```bash
docker compose up --build
```

The D455 Viewer window should appear on the Ubuntu desktop. Stop with `Ctrl+C`, then remove the stopped container with:

```bash
docker compose down
```

## Troubleshooting

### Qt / GUI display error

Check that you are running inside an active Ubuntu desktop session:

```bash
echo "$DISPLAY"
```

Repeat `xhost +local:docker`, then retry.

### Camera not detected

First confirm the camera is visible to the Ubuntu host with `lsusb`. Check the host-side RealSense udev rules and confirm the camera works on the host before troubleshooting Docker USB passthrough.

### pyrealsense2 fails during image build

Check the pip error. The package needs a wheel compatible with Python 3.11 and your host CPU architecture. Keep the host librealsense setup and Python wrapper versions compatible.

## Security note

`privileged: true` is included only to simplify first-time USB troubleshooting. It grants broad host-device access. Do not use this configuration for untrusted containers or shared/production systems. Once the camera works, replace it with narrowly scoped USB access and appropriate host permissions.

## Limitations

- This configuration targets Docker Engine on Linux. Windows Docker Desktop does not offer the same straightforward direct USB passthrough.
- The Windows `.venv` is not used; Docker creates a separate Linux Python 3.11 environment.
- This packages the current camera-viewer prototype, not the six future testing modules.
