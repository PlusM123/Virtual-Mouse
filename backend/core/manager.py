from __future__ import annotations

from typing import Optional

import cv2

from core.detector import HandDetector
from core.strategies.mouse_ctrl import MouseControlStrategy
from core.strategies.page_ctrl import PageControlStrategy
from utils.config import config


class Manager:
    def __init__(self) -> None:
        self.detector = HandDetector()
        self.mouse_strategy = MouseControlStrategy()
        self.page_strategy = PageControlStrategy()

    def process_frame(self, frame: cv2.Mat) -> Optional[cv2.Mat]:
        if frame is None:
            return None
        landmarks = self.detector.process(frame)
        image_shape = frame.shape[:2]
        if not config.enabled:
            return frame
        if config.mode == "scroll":
            self.page_strategy.process(landmarks, image_shape)
        else:
            self.mouse_strategy.process(landmarks, image_shape)
        return frame
