from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from app.config import get_settings

async def create_checkpointer():
    settings = get_settings()

    checkpointer = AsyncPostgresSaver.from_conn_string(
        settings.checkpoint_database_url
    )

    return checkpointer