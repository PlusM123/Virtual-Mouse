from __future__ import annotations

import asyncio
import json
from typing import Optional

import cv2
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from camera import Camera
from core.manager import Manager
from utils.config import config


app = FastAPI()
_camera: Optional[Camera] = None
_manager: Optional[Manager] = None


def set_camera(camera: Camera) -> None:
    global _camera
    _camera = camera


def set_manager(manager: Manager) -> None:
    global _manager
    _manager = manager


async def _send_frames(websocket: WebSocket) -> None:
    while True:
        if _camera is None:
            await asyncio.sleep(0.05)
            continue
        frame = _camera.get_frame()
        if frame is None:
            await asyncio.sleep(0.01)
            continue
            
        # 让 Manager 处理帧（手势识别、鼠标控制、绘制骨架）
        if _manager is not None:
            frame = _manager.process_frame(frame)
            
        success, encoded = cv2.imencode(".jpg", frame)
        if not success:
            await asyncio.sleep(0.01)
            continue
        await websocket.send_bytes(encoded.tobytes())
        await asyncio.sleep(0.03)


async def _receive_messages(websocket: WebSocket) -> None:
    while True:
        message = await websocket.receive_text()
        try:
            payload = json.loads(message)
        except json.JSONDecodeError:
            continue
        if payload.get("type") == "config" and isinstance(payload.get("data"), dict):
            config.update(payload["data"])


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await websocket.accept()
    sender = asyncio.create_task(_send_frames(websocket))
    receiver = asyncio.create_task(_receive_messages(websocket))
    try:
        done, pending = await asyncio.wait(
            {sender, receiver},
            return_when=asyncio.FIRST_EXCEPTION,
        )
        for task in done:
            if task.exception():
                raise task.exception()
    except WebSocketDisconnect:
        pass
    finally:
        for task in (sender, receiver):
            task.cancel()
