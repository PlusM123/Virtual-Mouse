from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal, Any


@dataclass
class Config:
    enabled: bool = False
    showVideo: bool = True
    mode: Literal["mouse", "scroll"] = "mouse"
    mouseSensitivity: float = 0.5
    clickGesture: Literal["pinch", "two_finger", "three_finger", "none"] = "pinch"
    rightClickGesture: Literal["two_finger", "three_finger", "pinch", "none"] = "two_finger"
    fourFingerDrag: bool = False
    scrollSensitivity: float = 0.5
    scrollMode: Literal["vertical", "horizontal"] = "vertical"
    scrollGesture: Literal["fist", "thumbsUp"] = "fist"

    def update(self, data: dict[str, Any]) -> None:
        for key, value in data.items():
            if hasattr(self, key):
                setattr(self, key, value)
        print("Config updated:", self.to_dict())

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


config = Config()
