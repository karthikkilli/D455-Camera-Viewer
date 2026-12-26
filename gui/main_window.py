import numpy as np
import cv2
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QGridLayout, QGroupBox, QMessageBox
)
from workers.camera_worker import CameraWorker

class ImagePanel(QLabel):
    def __init__(self, title):
        super().__init__("Waiting for camera…")
        self.setAlignment(Qt.AlignCenter)
        self.setMinimumSize(320, 240)
        self.setStyleSheet("background:#151922;color:#cbd5e1;border:1px solid #334155;border-radius:8px;")
        self.setText(f"{title}\nWaiting for camera…")

    def show_frame(self, frame):
        if frame is None:
            return
        if frame.ndim == 2:
            frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)
        else:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = frame.shape
        image = QImage(frame.data, w, h, ch * w, QImage.Format_RGB888).copy()
        self.setPixmap(QPixmap.fromImage(image).scaled(
            self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        ))

    def resizeEvent(self, event):
        super().resizeEvent(event)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Intel RealSense D455 — Camera Viewer")
        self.resize(1100, 760)
        self.worker = None

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)

        heading = QLabel("D455 CAMERA VIEWER")
        heading.setStyleSheet("font-size:22px;font-weight:700;color:#0f172a;padding:8px;")
        root.addWidget(heading)

        self.status = QLabel("Camera: not started")
        self.status.setStyleSheet("padding:8px;background:#e2e8f0;border-radius:6px;")
        root.addWidget(self.status)

        grid = QGridLayout()
        self.rgb_panel = ImagePanel("RGB")
        self.depth_panel = ImagePanel("DEPTH")
        self.ir_panel = ImagePanel("INFRARED")
        grid.addWidget(self._group("RGB stream", self.rgb_panel), 0, 0)
        grid.addWidget(self._group("Depth stream (colorized)", self.depth_panel), 0, 1)
        grid.addWidget(self._group("Infrared stream", self.ir_panel), 1, 0, 1, 2)
        root.addLayout(grid)

        info = QHBoxLayout()
        self.distance = QLabel("Center distance: —")
        self.fps = QLabel("FPS: —")
        for label in (self.distance, self.fps):
            label.setStyleSheet("font-size:16px;font-weight:600;padding:8px;")
            info.addWidget(label)
        root.addLayout(info)

        controls = QHBoxLayout()
        self.start_btn = QPushButton("Start camera")
        self.stop_btn = QPushButton("Stop camera")
        self.stop_btn.setEnabled(False)
        self.start_btn.clicked.connect(self.start_camera)
        self.stop_btn.clicked.connect(self.stop_camera)
        controls.addWidget(self.start_btn)
        controls.addWidget(self.stop_btn)
        root.addLayout(controls)

        note = QLabel("Connect the D455 directly to a USB 3 port. Close RealSense Viewer or other apps using the camera.")
        note.setWordWrap(True)
        note.setStyleSheet("color:#475569;padding:6px;")
        root.addWidget(note)

    def _group(self, title, panel):
        group = QGroupBox(title)
        layout = QVBoxLayout(group)
        layout.addWidget(panel)
        return group

    def start_camera(self):
        self.start_btn.setEnabled(False)
        self.status.setText("Camera: starting…")
        self.worker = CameraWorker()
        self.worker.frames_ready.connect(self.update_frames)
        self.worker.status.connect(self.status.setText)
        self.worker.failed.connect(self.camera_failed)
        self.worker.finished.connect(self.worker_finished)
        self.worker.start()
        self.stop_btn.setEnabled(True)

    def update_frames(self, rgb, depth, infrared, distance, fps):
        self.rgb_panel.show_frame(rgb)
        self.depth_panel.show_frame(depth)
        self.ir_panel.show_frame(infrared)
        self.distance.setText(f"Center ROI distance: {distance:.2f} m" if distance is not None else "Center ROI distance: invalid")
        self.fps.setText(f"FPS: {fps:.1f}")

    def camera_failed(self, message):
        QMessageBox.critical(self, "Camera error", message)
        self.status.setText("Camera: error")

    def stop_camera(self):
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.status.setText("Camera: stopping…")
            self.stop_btn.setEnabled(False)

    def worker_finished(self):
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        if self.status.text() != "Camera: error":
            self.status.setText("Camera: stopped")

    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.worker.wait(3000)
        event.accept()
