
import asyncio
import os
import logging

import uvicorn

from services.api.Inbound.server import create_api


logger = logging.getLogger(__name__)


class InternalAPIServer:

    def __init__(self, bot):
        self.bot = bot
        self.server = None
        self.task = None

    async def start(self):
        if self.task is not None and not self.task.done():
            logger.warning("Internal API is already running.")
            return

        app = create_api(self.bot)

        config = uvicorn.Config(
            app,
            host="0.0.0.0",
            port=int(os.getenv("INTERNAL_API_PORT")),
            log_level="warning",
            access_log=False,
        )

        self.server = uvicorn.Server(config)

        self.task = asyncio.create_task(
            self.server.serve(),
            name="growlink-api-server",
        )

        logger.info(
            "GrowLink Internal API started on port %s.",
            config.port,
        )

    async def stop(self):
        if self.server is None or self.task is None:
            return

        if self.task.done():
            try:
                self.task.result()
            except asyncio.CancelledError:
                pass
            except Exception:
                logger.exception("Internal API berhenti dengan error.")

            return

        logger.info("Menghentikan Internal API...")

        self.server.should_exit = True

        try:
            await asyncio.wait_for(
                asyncio.shield(self.task),
                timeout=15,
            )

            logger.info("Internal API berhasil dihentikan.")

        except asyncio.TimeoutError:
            logger.warning(
                "Internal API shutdown timeout. Memaksa penghentian."
            )

            self.server.force_exit = True

            try:
                await asyncio.wait_for(
                    asyncio.shield(self.task),
                    timeout=5,
                )

            except asyncio.TimeoutError:
                self.task.cancel()

                await asyncio.gather(
                    self.task,
                    return_exceptions=True,
                )

            except Exception:
                logger.exception(
                    "Kesalahan saat menghentikan Internal API."
                )

        except Exception:
            logger.exception(
                "Kesalahan saat menghentikan Internal API."
            )
