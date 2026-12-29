from fastapi import FastAPI

from services.api.Inbound.routes import clash


def create_api(bot):
    app = FastAPI(
        title="GrowLink Internal API",
        docs_url=None,
        redoc_url=None,
    )

    app.state.bot = bot

    app.include_router(clash.router)

    return app