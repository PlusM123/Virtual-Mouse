from __future__ import annotations

import uvicorn

from bridge import app, set_camera, set_manager
from camera import Camera
from core.manager import Manager


camera = Camera()
manager = Manager()

set_camera(camera)
set_manager(manager)


@app.on_event("shutdown")
def shutdown_event() -> None:
    camera.stop()


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
