from __future__ import annotations

import time
from typing import Optional

import cv2
import mediapipe as mp

from utils.filter import OneEuroFilter2D


class HandDetector:
    _instance: Optional["HandDetector"] = None

    def __new__(cls, *args, **kwargs) -> "HandDetector":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(
        self,
        max_num_hands: int = 1,
        min_detection_confidence: float = 0.6,
        min_tracking_confidence: float = 0.6,
    ) -> None:
        if getattr(self, "_initialized", False):
            return
        self._initialized = True
        self._mp_hands = mp.solutions.hands
        self._hands = self._mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_num_hands,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        self._drawer = mp.solutions.drawing_utils
        self._filters = {
            4: OneEuroFilter2D(min_cutoff=1.0, beta=0.3, d_cutoff=1.0),
            8: OneEuroFilter2D(min_cutoff=1.0, beta=0.3, d_cutoff=1.0),
            12: OneEuroFilter2D(min_cutoff=1.0, beta=0.3, d_cutoff=1.0),
        }

    def process(self, image: cv2.Mat) -> Optional[list[tuple[float, float]]]:
        if image is None:
            return None
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = self._hands.process(rgb_image)
        if not results.multi_hand_landmarks:
            return None
        hand_landmarks = results.multi_hand_landmarks[0]
        self._drawer.draw_landmarks(
            image,
            hand_landmarks,
            self._mp_hands.HAND_CONNECTIONS,
        )
        timestamp = time.time()
        landmarks: list[tuple[float, float]] = []
        for index, landmark in enumerate(hand_landmarks.landmark):
            x = float(landmark.x)
            y = float(landmark.y)
            if index in self._filters:
                x, y = self._filters[index].filter(x, y, timestamp)
            landmarks.append((x, y))
        return landmarks
