from __future__ import annotations

import logging
from pathlib import Path

from aiohttp import web

log = logging.getLogger(__name__)
MINIAPP_DIR = Path(__file__).resolve().parent / "static" / "miniapp"


async def health(_: web.Request) -> web.Response:
    return web.json_response({"ok": True, "service": "emad-viva-storebot"})


async def miniapp_index(_: web.Request) -> web.Response:
    """Serve the customer Mini App shell. Business actions remain backend-gated."""
    return web.FileResponse(MINIAPP_DIR / "index.html")


async def miniapp_simulator(_: web.Request) -> web.Response:
    """Serve a browser-based Telegram chat simulator for local UI review."""
    return web.FileResponse(MINIAPP_DIR / "telegram-simulator.html")


def make_app() -> web.Application:
    app = web.Application()
    app.router.add_get("/health", health)
    app.router.add_get("/miniapp", lambda _: web.HTTPFound("/miniapp/"))
    app.router.add_get("/miniapp/", miniapp_index)
    app.router.add_get("/miniapp/simulator", miniapp_simulator)
    app.router.add_get("/miniapp/telegram-simulator.html", miniapp_simulator)
    app.router.add_static("/miniapp/assets/", MINIAPP_DIR / "assets", show_index=False, append_version=True)
    return app


async def start_health_server(port: int) -> web.AppRunner:
    runner = web.AppRunner(make_app(), access_log=None)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", port).start()
    log.info("health endpoint listening on port %s", port)
    return runner
