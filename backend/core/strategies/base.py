from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional, Tuple


class BaseStrategy(ABC):
    mirror_x = True

    @abstractmethod
    def process(
        self,
        landmarks: Optional[list[tuple[float, float]]],
        image_shape: tuple[int, int] | None,
    ) -> None:
        ...

    def _get_screen_size(self) -> Tuple[int, int]:
        try:
            import pyautogui

            size = pyautogui.size()
            return int(size.width), int(size.height)
        except Exception:
            try:
                import autopy

                size = autopy.screen.size()
                return int(size.width), int(size.height)
            except Exception:
                return 1920, 1080

    def map_coordinates(
        self, x: float, y: float, image_shape: tuple[int, int] | None
    ) -> tuple[int, int]:
        sw, sh = self._get_screen_size()
        if self.mirror_x:
            x = 1.0 - x
        if image_shape is None:
            return int(x * sw), int(y * sh)
        h, w = image_shape
        if w <= 0 or h <= 0:
            return int(x * sw), int(y * sh)
        s = min(sw / w, sh / h)
        ox = (sw - w * s) * 0.5
        oy = (sh - h * s) * 0.5
        sx = ox + x * w * s
        sy = oy + y * h * s
        if sx < 0:
            sx = 0
        if sy < 0:
            sy = 0
        if sx > sw - 1:
            sx = sw - 1
        if sy > sh - 1:
            sy = sh - 1
        return int(sx), int(sy)
