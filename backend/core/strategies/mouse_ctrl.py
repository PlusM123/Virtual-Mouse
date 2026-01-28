from __future__ import annotations

import math
import time
from typing import Optional

from utils.config import config

from core.strategies.base import BaseStrategy

try:
    import pyautogui

    _MOUSE_BACKEND = "pyautogui"
except Exception:
    pyautogui = None
    try:
        import autopy

        _MOUSE_BACKEND = "autopy"
    except Exception:
        autopy = None
        _MOUSE_BACKEND = "none"


class MouseControlStrategy(BaseStrategy):
    def __init__(self) -> None:
        self._last_left_click = 0.0
        self._last_right_click = 0.0
        self._left_pressed = False
        self._right_pressed = False
        self._dragging = False
        self._debounce = 0.35
        self.mirror_x = False

    def process(
        self,
        landmarks: Optional[list[tuple[float, float]]],
        image_shape: tuple[int, int] | None,
    ) -> None:
        if landmarks is None or len(landmarks) < 21:
            self._release_buttons()
            return
        if _MOUSE_BACKEND == "none":
            return
        index_tip = landmarks[8]
        sx, sy = self._map_with_sensitivity(index_tip[0], index_tip[1], image_shape)
        self._move_cursor(sx, sy)
        now = time.time()
        click_gesture = config.clickGesture
        right_gesture = config.rightClickGesture
        left_active = self._gesture_active(click_gesture, landmarks)
        right_active = self._gesture_active(right_gesture, landmarks)
        if left_active and not self._left_pressed and now - self._last_left_click > self._debounce:
            self._click("left")
            self._last_left_click = now
        if right_active and not self._right_pressed and now - self._last_right_click > self._debounce:
            self._click("right")
            self._last_right_click = now
        self._left_pressed = left_active
        self._right_pressed = right_active
        drag_enabled = bool(config.fourFingerDrag)
        dragging_now = drag_enabled and self._four_fingers_up(landmarks)
        if dragging_now and not self._dragging:
            self._mouse_down()
        if not dragging_now and self._dragging:
            self._mouse_up()
        self._dragging = dragging_now

    def _map_with_sensitivity(
        self, x: float, y: float, image_shape: tuple[int, int] | None
    ) -> tuple[int, int]:
        sensitivity = float(config.mouseSensitivity)
        if sensitivity <= 0:
            sensitivity = 0.1
        cx = (x - 0.5) / sensitivity + 0.5
        cy = (y - 0.5) / sensitivity + 0.5
        if cx < 0:
            cx = 0
        if cy < 0:
            cy = 0
        if cx > 1:
            cx = 1
        if cy > 1:
            cy = 1
        return self.map_coordinates(cx, cy, image_shape)

    def _distance(
        self, a: tuple[float, float], b: tuple[float, float]
    ) -> float:
        dx = a[0] - b[0]
        dy = a[1] - b[1]
        return math.hypot(dx, dy)

    def _gesture_active(
        self, gesture: str, landmarks: list[tuple[float, float]]
    ) -> bool:
        if gesture == "pinch":
            return self._distance(landmarks[4], landmarks[8]) < 0.04
        if gesture == "two_finger":
            return self._distance(landmarks[8], landmarks[12]) < 0.035
        if gesture == "three_finger":
            d1 = self._distance(landmarks[8], landmarks[12])
            d2 = self._distance(landmarks[12], landmarks[16])
            return d1 < 0.045 and d2 < 0.045
        return False

    def _four_fingers_up(self, landmarks: list[tuple[float, float]]) -> bool:
        return (
            landmarks[8][1] < landmarks[6][1]
            and landmarks[12][1] < landmarks[10][1]
            and landmarks[16][1] < landmarks[14][1]
            and landmarks[20][1] < landmarks[18][1]
        )

    def _move_cursor(self, x: int, y: int) -> None:
        if _MOUSE_BACKEND == "pyautogui" and pyautogui is not None:
            pyautogui.moveTo(x, y)
            return
        if _MOUSE_BACKEND == "autopy" and autopy is not None:
            autopy.mouse.move(x, y)

    def _click(self, button: str) -> None:
        if _MOUSE_BACKEND == "pyautogui" and pyautogui is not None:
            pyautogui.click(button=button)
            return
        if _MOUSE_BACKEND == "autopy" and autopy is not None:
            if button == "left":
                autopy.mouse.click(autopy.mouse.Button.LEFT)
            else:
                autopy.mouse.click(autopy.mouse.Button.RIGHT)

    def _mouse_down(self) -> None:
        if _MOUSE_BACKEND == "pyautogui" and pyautogui is not None:
            pyautogui.mouseDown()
            return
        if _MOUSE_BACKEND == "autopy" and autopy is not None:
            autopy.mouse.toggle(True)

    def _mouse_up(self) -> None:
        if _MOUSE_BACKEND == "pyautogui" and pyautogui is not None:
            pyautogui.mouseUp()
            return
        if _MOUSE_BACKEND == "autopy" and autopy is not None:
            autopy.mouse.toggle(False)

    def _release_buttons(self) -> None:
        if self._dragging:
            self._mouse_up()
        self._dragging = False
        self._left_pressed = False
        self._right_pressed = False
