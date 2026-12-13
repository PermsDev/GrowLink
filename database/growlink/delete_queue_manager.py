from database.database import get_grow_pool as get_pool
from asyncmy.cursors import DictCursor


# ==================================================
# CREATE / UPDATE QUEUE
# ==================================================
async def upsert_delete_queue(
    channel_id: int,
    message_id: int,
    delete_at: float,
    queue_key: str | None = None,
):
    pool = get_pool()

    async with pool.acquire() as conn:
        try:
            async with conn.cursor() as cursor:
                await cursor.execute("""
                    INSERT INTO delete_queue_db (
                        channel_id,
                        message_id,
                        delete_at,
                        queue_key
                    )
                    VALUES (%s, %s, %s, %s)

                    ON DUPLICATE KEY UPDATE
                        channel_id = VALUES(channel_id),
                        delete_at = VALUES(delete_at),
                        queue_key = VALUES(queue_key)
                """, (
                    channel_id,
                    message_id,
                    delete_at,
                    queue_key,
                ))

            await conn.commit()

        except Exception:
            await conn.rollback()
            raise


# ==================================================
# GET QUEUE BY CHANNEL AND KEY
# ==================================================
async def get_delete_queue_by_key(
    channel_id: int,
    queue_key: str,
):
    pool = get_pool()

    async with pool.acquire() as conn:
        async with conn.cursor(DictCursor) as cursor:
            await cursor.execute("""
                SELECT *
                FROM delete_queue_db
                WHERE channel_id = %s
                AND queue_key = %s
                LIMIT 1
            """, (
                channel_id,
                queue_key,
            ))

            result = await cursor.fetchone()

    return result


# ==================================================
# UPDATE QUEUE TIMER
# ==================================================
async def update_delete_queue(
    message_id: int,
    delete_at: float,
    queue_key: str | None = None,
):
    pool = get_pool()

    async with pool.acquire() as conn:
        try:
            async with conn.cursor() as cursor:
                if queue_key is None:
                    await cursor.execute("""
                        UPDATE delete_queue_db
                        SET delete_at = %s
                        WHERE message_id = %s
                    """, (
                        delete_at,
                        message_id,
                    ))
                else:
                    await cursor.execute("""
                        UPDATE delete_queue_db
                        SET delete_at = %s
                        WHERE message_id = %s
                        AND queue_key = %s
                    """, (
                        delete_at,
                        message_id,
                        queue_key,
                    ))

            await conn.commit()

        except Exception:
            await conn.rollback()
            raise


# ==================================================
# GET ALL QUEUE
# ==================================================
async def get_delete_queue():
    pool = get_pool()

    async with pool.acquire() as conn:
        async with conn.cursor(DictCursor) as cursor:
            await cursor.execute("""
                SELECT *
                FROM delete_queue_db
                ORDER BY delete_at ASC
            """)

            result = await cursor.fetchall()

    return result


# ==================================================
# GET EXPIRED QUEUE
# ==================================================
async def get_expired_delete_queue(
    current_time: float,
):
    pool = get_pool()

    async with pool.acquire() as conn:
        async with conn.cursor(DictCursor) as cursor:
            await cursor.execute("""
                SELECT *
                FROM delete_queue_db
                WHERE delete_at <= %s
                ORDER BY delete_at ASC
            """, (
                current_time,
            ))

            result = await cursor.fetchall()

    return result


# ==================================================
# DELETE QUEUE ITEM
# ==================================================
async def delete_queue_item(
    message_id: int,
):
    pool = get_pool()

    async with pool.acquire() as conn:
        try:
            async with conn.cursor() as cursor:
                await cursor.execute("""
                    DELETE FROM delete_queue_db
                    WHERE message_id = %s
                """, (
                    message_id,
                ))

            await conn.commit()

        except Exception:
            await conn.rollback()
            raise


# ==================================================
# CLEAR ALL QUEUE
# ==================================================
async def clear_delete_queue():
    pool = get_pool()

    async with pool.acquire() as conn:
        try:
            async with conn.cursor() as cursor:
                await cursor.execute("""
                    DELETE FROM delete_queue_db
                """)

            await conn.commit()

        except Exception:
            await conn.rollback()
            raise
