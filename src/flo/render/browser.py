"""Browser ELK transport for Python running in Pyodide."""

from __future__ import annotations

import asyncio
import json
import math
from importlib import import_module
from typing import Any

from .layout_core.elk_errors import (
    ElkEngineError,
    ElkEngineProtocolError,
    ElkEngineTimeoutError,
    ElkRuntimeUnavailableError,
)


class BrowserElkLayout:
    """Reuse a dedicated browser worker from a self-hosted FLO asset release.

    Supply a URL to the released `elk-worker.min.js` on the notebook origin.
    Keep one instance per notebook and pass it to `render_artifact_async`.
    """

    def __init__(self, worker_url: str, *, timeout_seconds: float = 10.0) -> None:
        """Configure the worker URL and the startup and layout time budget."""
        if not math.isfinite(timeout_seconds) or timeout_seconds <= 0:
            raise ValueError("The ELK worker timeout must be positive and finite.")
        self._worker_url = worker_url
        self._timeout = timeout_seconds
        self._lock = asyncio.Lock()
        self._worker: Any = None
        self._request_id = 0

    async def __call__(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Return ELK layout JSON, resetting the worker on a failed request."""
        async with self._lock:
            try:
                async with asyncio.timeout(self._timeout):
                    worker = await self._get_worker()
                    reply = await self._exchange(
                        worker, {"cmd": "layout", "graph": payload}
                    )
                    if not isinstance(reply, dict) or reply.get("id") != payload.get(
                        "id"
                    ):
                        raise ElkEngineProtocolError(
                            "ELK worker returned an invalid layout."
                        )
                    return reply
            except TimeoutError as exc:
                self._reset()
                raise ElkEngineTimeoutError(
                    f"ELK worker timed out after {self._timeout:g}s."
                ) from exc
            except Exception, asyncio.CancelledError:
                self._reset()
                raise

    async def aclose(self) -> None:
        """Release the worker once the current render finishes."""
        async with self._lock:
            self._reset()

    async def _get_worker(self) -> Any:
        if self._worker is None:
            try:
                js = import_module("js")
                self._worker = js.Worker.new(self._worker_url)
            except Exception as exc:
                raise ElkRuntimeUnavailableError(
                    f"Could not start ELK browser worker at {self._worker_url!r}."
                ) from exc
            await self._exchange(
                self._worker, {"cmd": "register", "algorithms": ["layered"]}
            )
        return self._worker

    def _reset(self) -> None:
        if self._worker is not None:
            self._worker.terminate()
            self._worker = None

    async def _exchange(self, worker: Any, request: dict[str, Any]) -> Any:
        js = import_module("js")
        create_proxy = import_module("pyodide.ffi").create_proxy
        self._request_id += 1
        request_id = self._request_id
        future = asyncio.get_running_loop().create_future()

        def receive(event: Any) -> None:
            if future.done():
                return
            try:
                message = event.data
                if message.id != request_id:
                    raise ElkEngineProtocolError(
                        "ELK worker returned an unexpected reply."
                    )
                if js.Object.hasOwn(message, "error"):
                    detail = getattr(message.error, "message", None)
                    raise ElkEngineError(
                        f"ELK worker layout failed: {detail or message.error}"
                    )
                data = (
                    js.JSON.stringify(message.data)
                    if js.Object.hasOwn(message, "data")
                    else None
                )
                future.set_result(json.loads(data) if data is not None else None)
            except ElkEngineError as exc:
                future.set_exception(exc)
            except Exception as exc:
                error = ElkEngineProtocolError(
                    "ELK worker returned an unreadable reply."
                )
                error.__cause__ = exc
                future.set_exception(error)

        def failed(event: Any) -> None:
            if not future.done():
                detail = getattr(event, "message", None) or "No browser error detail."
                future.set_exception(
                    ElkEngineError(
                        f"ELK worker failed at {self._worker_url!r}: {detail}"
                    )
                )

        message_handler = create_proxy(receive)
        error_handler = create_proxy(failed)
        try:
            worker.onmessage = message_handler
            worker.onerror = error_handler
            worker.onmessageerror = error_handler
            worker.postMessage(js.JSON.parse(json.dumps({**request, "id": request_id})))
            return await future
        finally:
            worker.onmessage = None
            worker.onerror = None
            worker.onmessageerror = None
            message_handler.destroy()
            error_handler.destroy()
