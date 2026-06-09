"""
PhoneBot 摄像头视频流
USB 摄像头采集 + MJPEG 推流
"""
import cv2
import threading
import time
from config import CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT, MJPEG_QUALITY


class CameraStreamer:
    """USB 摄像头 MJPEG 视频流"""

    def __init__(self):
        self._cap = None
        self._frame = None
        self._running = False
        self._lock = threading.Lock()
        self._thread = None

    def start(self):
        """启动摄像头采集"""
        self._cap = cv2.VideoCapture(CAMERA_INDEX)
        if not self._cap.isOpened():
            raise RuntimeError(f"无法打开摄像头 (index={CAMERA_INDEX})")

        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
        self._cap.set(cv2.CAP_PROP_FPS, 30)
        self._cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # 最小缓冲减少延迟

        actual_w = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_h = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        print(f"[Camera] 摄像头已启动: {actual_w}x{actual_h}")

        self._running = True
        self._thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """停止采集"""
        self._running = False
        if self._thread:
            self._thread.join(timeout=3)
        if self._cap:
            self._cap.release()
        print("[Camera] 摄像头已关闭")

    def _capture_loop(self):
        """后台采集线程"""
        while self._running:
            ret, frame = self._cap.read()
            if not ret:
                time.sleep(0.01)
                continue

            # 可选：叠加十字准心
            h, w = frame.shape[:2]
            cv2.line(frame, (w // 2 - 20, h // 2), (w // 2 + 20, h // 2), (0, 255, 0), 1)
            cv2.line(frame, (w // 2, h // 2 - 20), (w // 2, h // 2 + 20), (0, 255, 0), 1)

            with self._lock:
                self._frame = frame

    def get_frame_jpeg(self):
        """获取当前帧的 JPEG 编码数据"""
        with self._lock:
            if self._frame is None:
                return None
            ret, buffer = cv2.imencode('.jpg', self._frame,
                                       [cv2.IMWRITE_JPEG_QUALITY, MJPEG_QUALITY])
            if not ret:
                return None
            return buffer.tobytes()

    def generate_mjpeg(self):
        """生成 MJPEG 流 (Flask response generator)"""
        while self._running:
            jpeg_data = self.get_frame_jpeg()
            if jpeg_data is None:
                time.sleep(0.05)
                continue
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + jpeg_data + b'\r\n')
            time.sleep(0.033)  # ~30fps

    def get_resolution(self):
        """获取实际分辨率"""
        if self._cap is None:
            return CAMERA_WIDTH, CAMERA_HEIGHT
        return (int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT)))

    def capture_snapshot(self, filepath):
        """保存一张截图"""
        with self._lock:
            if self._frame is None:
                return False
            cv2.imwrite(filepath, self._frame)
            return True


# 全局单例
camera = CameraStreamer()
