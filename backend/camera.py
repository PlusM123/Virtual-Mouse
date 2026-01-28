from __future__ import annotations

import threading
import time
from typing import Optional

import cv2


class Camera:
    def __init__(self, index: int = 0) -> None:
        self._cap = cv2.VideoCapture(index)
        self._lock = threading.Lock()
        self._frame: Optional[cv2.Mat] = None
        self._running = True
        self._thread = threading.Thread(target=self._update, daemon=True)
        self._thread.start()

    def _update(self) -> None:
        while self._running:
            if not self._cap.isOpened():
                time.sleep(0.1)
                continue
            success, frame = self._cap.read()
            if not success:
                time.sleep(0.01)
                continue
            # 左右翻转，使操作符合直觉（镜像）
            frame = cv2.flip(frame, 1)
            with self._lock:
                self._frame = frame

    def get_frame(self) -> Optional[cv2.Mat]:
        with self._lock:
            if self._frame is None:
                return None
            return self._frame.copy()

    def stop(self) -> None:
        self._running = False
        if self._thread.is_alive():
            self._thread.join(timeout=1)
        if self._cap and self._cap.isOpened():
            self._cap.release()
