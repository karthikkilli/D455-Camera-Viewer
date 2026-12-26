import time
import numpy as np
import pyrealsense2 as rs
from PySide6.QtCore import QThread, Signal

class CameraWorker(QThread):
    frames_ready = Signal(object, object, object, object, float)
    status = Signal(str)
    failed = Signal(str)

    def __init__(self):
        super().__init__()
        self._running = True
        self.pipeline = None

    def stop(self):
        self._running = False

    def run(self):
        try:
            self.pipeline = rs.pipeline()
            config = rs.config()
            config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)
            config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
            config.enable_stream(rs.stream.infrared, 1, 640, 480, rs.format.y8, 30)

            self.status.emit("Camera: connecting to D455…")
            profile = self.pipeline.start(config)
            depth_sensor = profile.get_device().first_depth_sensor()
            depth_scale = depth_sensor.get_depth_scale()
            align = rs.align(rs.stream.color)
            colorizer = rs.colorizer()
            self.status.emit("Camera: streaming")

            previous = time.perf_counter()
            fps = 0.0

            while self._running:
                frames = self.pipeline.wait_for_frames(5000)
                aligned = align.process(frames)
                depth_frame = aligned.get_depth_frame()
                color_frame = aligned.get_color_frame()
                ir_frame = frames.get_infrared_frame(1)

                if not depth_frame or not color_frame:
                    continue

                rgb = np.asanyarray(color_frame.get_data()).copy()
                depth_raw = np.asanyarray(depth_frame.get_data())
                depth_color = np.asanyarray(colorizer.colorize(depth_frame).get_data()).copy()
                infrared = np.asanyarray(ir_frame.get_data()).copy() if ir_frame else None

                # Median of valid depth samples in a central 40x40 region.
                h, w = depth_raw.shape
                roi = depth_raw[max(0, h//2-20):min(h, h//2+20),
                                max(0, w//2-20):min(w, w//2+20)]
                valid = roi[roi > 0]
                distance = float(np.median(valid) * depth_scale) if valid.size else None

                now = time.perf_counter()
                instant_fps = 1.0 / max(now - previous, 1e-6)
                fps = instant_fps if fps == 0 else (0.85 * fps + 0.15 * instant_fps)
                previous = now
                self.frames_ready.emit(rgb, depth_color, infrared, distance, fps)

        except Exception as exc:
            self.failed.emit(
                f"Could not start/read the RealSense camera.\n\n{exc}\n\n"
                "Check USB 3 connection, camera permissions, SDK/pyrealsense2 installation, "
                "and close other programs using the camera."
            )
        finally:
            if self.pipeline is not None:
                try:
                    self.pipeline.stop()
                except Exception:
                    pass
            self.status.emit("Camera: stopped")
