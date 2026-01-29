from __future__ import annotations

import time
from typing import Optional

from utils.config import config

from core.strategies.base import BaseStrategy

try:
    import pyautogui

    _SCROLL_BACKEND = "pyautogui"
except Exception:
    pyautogui = None
    try:
        import autopy

        _SCROLL_BACKEND = "autopy"
    except Exception:
        autopy = None
        _SCROLL_BACKEND = "none"


class PageControlStrategy(BaseStrategy):
    def __init__(self) -> None:
        self._last_trigger = 0.0
        self._last_palm_y: float | None = None
        self._debounce = 0.45
        self._gesture_locked = False  # 状态锁：用于强制“触发一次后必须松开”

    def process(
        self,
        landmarks: Optional[list[tuple[float, float]]],
        image_shape: tuple[int, int] | None,
    ) -> None:
        if landmarks is None or len(landmarks) < 21:
            self._last_palm_y = None
            self._gesture_locked = False  # 没有手时，重置锁
            return
        if _SCROLL_BACKEND == "none":
            return

        scroll_mode = config.scrollMode

        # 左右翻页模式：仅支持手势翻页
        if scroll_mode == "horizontal":
            gesture = config.scrollGesture
            triggered = False

            if gesture == "thumbsUp" and self._is_thumbs_up(landmarks):
                triggered = True

            if triggered:
                # 如果当前已经被锁定（即上次触发后还没有松开），则忽略
                if self._gesture_locked:
                    return

                # 执行翻页
                self._page_down()
                self._last_palm_y = None
                self._gesture_locked = True  # 触发成功，上锁
                return
            
            # 如果没有检测到触发手势，则解锁，允许下一次触发
            self._gesture_locked = False
            
            # 翻页模式下不执行连续滚动
            self._last_palm_y = None
            return

        # 上下滑动模式：仅支持连续滚动
        elif scroll_mode == "vertical":
            self._continuous_scroll(landmarks)
            return

    def _is_thumbs_up(self, landmarks: list[tuple[float, float]]) -> bool:
        thumb_up = landmarks[4][1] < landmarks[3][1] and landmarks[4][1] < landmarks[2][1]
        others_down = (
            landmarks[8][1] > landmarks[6][1]
            and landmarks[12][1] > landmarks[10][1]
            and landmarks[16][1] > landmarks[14][1]
            and landmarks[20][1] > landmarks[18][1]
        )
        return thumb_up and others_down

    def _page_up(self) -> None:
        if not self._debounced():
            return
        if _SCROLL_BACKEND == "pyautogui" and pyautogui is not None:
            pyautogui.press("pageup")
            return
        self._scroll_by(self._page_scroll_amount())

    def _page_down(self) -> None:
        if not self._debounced():
            return
        if _SCROLL_BACKEND == "pyautogui" and pyautogui is not None:
            pyautogui.press("pagedown")
            return
        self._scroll_by(-self._page_scroll_amount())

    def _continuous_scroll(self, landmarks: list[tuple[float, float]]) -> None:
        # Lazy initialization for existing instances or hot-reloads
        if not hasattr(self, "_locked_scroll_dir"):
            self._locked_scroll_dir = 0
            self._last_scroll_ts = 0.0
            self._scroll_lock_duration = 1

        palm_y = self._palm_center_y(landmarks)
        if self._last_palm_y is None:
            self._last_palm_y = palm_y
            return
            
        dy = palm_y - self._last_palm_y
        self._last_palm_y = palm_y
        
        sensitivity = self._scroll_sensitivity()
        amount = int(-dy * 700.0 * sensitivity)
        
        if amount == 0:
            return

        now = time.time()
        current_dir = 1 if amount > 0 else -1

        # 方向锁逻辑：如果方向改变且距离上次滚动时间过短，则忽略（防止回位误触）
        if self._locked_scroll_dir != 0 and current_dir != self._locked_scroll_dir:
            if now - self._last_scroll_ts < self._scroll_lock_duration:
                # 忽略此次反向移动
                return
            else:
                # 超过锁定期，允许反向
                self._locked_scroll_dir = current_dir
        
        # 首次或同向移动，更新方向
        if self._locked_scroll_dir == 0:
            self._locked_scroll_dir = current_dir
            
        self._last_scroll_ts = now
        self._scroll_by(amount)

    def _scroll_by(self, amount: int) -> None:
        if amount == 0:
            return
        if _SCROLL_BACKEND == "pyautogui" and pyautogui is not None:
            pyautogui.scroll(amount)
            return
        if _SCROLL_BACKEND == "autopy" and autopy is not None:
            scroll_fn = getattr(autopy.mouse, "scroll", None)
            if callable(scroll_fn):
                scroll_fn(amount)

    def _scroll_sensitivity(self) -> float:
        sensitivity = float(config.scrollSensitivity)
        if sensitivity <= 0:
            return 0.1
        return sensitivity

    def _page_scroll_amount(self) -> int:
        return int(600 * self._scroll_sensitivity())

    def _debounced(self) -> bool:
        now = time.time()
        if now - self._last_trigger < self._debounce:
            return False
        self._last_trigger = now
        return True

    def _palm_center_y(self, landmarks: list[tuple[float, float]]) -> float:
        return (
            landmarks[0][1]
            + landmarks[5][1]
            + landmarks[9][1]
            + landmarks[13][1]
            + landmarks[17][1]
        ) / 5.0
