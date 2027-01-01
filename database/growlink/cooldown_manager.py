
import time
import hashlib

from database.database import get_grow_pool as get_pool


def _get_lock_name(
    user_id: int,
    cooldown_key: str,
) -> str:
    value = f"{user_id}:{cooldown_key}"
    hashed = hashlib.sha256(value.encode()).hexdigest()[:40]

    return f"gl:cooldown:{hashed}"


# =========================
# GET COOLDOWN
# =========================
async def get_cooldown(
    user_id: int,
    cooldown_key: str,
) -> int | None:
    pool = get_pool()
    now = time.time()

    async with pool.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                """
                SELECT expires_at
                FROM gl_cooldowns
                WHERE user_id = %s
                  AND cooldown_key = %s
                  AND expires_at > %s
                LIMIT 1
                """,
                (
                    user_id,
                    cooldown_key,
                    now,
                ),
            )

            result = await cursor.fetchone()

            if not result:
                return None

            return max(0, int(result[0] - now))


# =========================
# SET COOLDOWN
# =========================
async def set_cooldown(
    user_id: int,
    cooldown_key: str,
    duration: int,
) -> None:
    pool = get_pool()

    now = time.time()
    expires_at = now + duration

    async with pool.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                """
                INSERT INTO gl_cooldowns (
                    user_id,
                    cooldown_key,
                    expires_at,
                    created_at
                )
                VALUES (%s, %s, %s, %s)

                ON DUPLICATE KEY UPDATE
                    expires_at = VALUES(expires_at),
                    created_at = VALUES(created_at)
                """,
                (
                    user_id,
                    cooldown_key,
                    expires_at,
                    now,
                ),
            )

        await conn.commit()


# =========================
# CHECK COOLDOWN
# =========================
async def is_on_cooldown(
    user_id: int,
    cooldown_key: str,
) -> bool:
    return await get_cooldown(
        user_id,
        cooldown_key,
    ) is not None


# =========================
# CLEANUP COOLDOWNS
# =========================
async def cleanup_cooldowns() -> int:
    pool = get_pool()
    now = time.time()

    async with pool.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                """
                DELETE FROM gl_cooldowns
                WHERE expires_at <= %s
                """,
                (now,),
            )

            deleted = cursor.rowcount

        await conn.commit()

        return deleted


# =========================
# ACQUIRE COOLDOWN LOCK
# =========================
async def acquire_cooldown_lock(
    user_id: int,
    cooldown_key: str,
    timeout: int = 10,
):
    pool = get_pool()
    conn = await pool.acquire()

    try:
        async with conn.cursor() as cursor:
            await cursor.execute(
                """
                SELECT GET_LOCK(%s, %s)
                """,
                (
                    _get_lock_name(user_id, cooldown_key),
                    timeout,
                ),
            )

            result = await cursor.fetchone()

            if result and result[0] == 1:
                return conn

            pool.release(conn)
            return None

    except Exception:
        pool.release(conn)
        raise


# =========================
# RELEASE COOLDOWN LOCK
# =========================
async def release_cooldown_lock(
    conn,
    user_id: int,
    cooldown_key: str,
) -> None:
    pool = get_pool()

    try:
        async with conn.cursor() as cursor:
            await cursor.execute(
                """
                SELECT RELEASE_LOCK(%s)
                """,
                (
                    _get_lock_name(user_id, cooldown_key),
                ),
            )

    finally:
        pool.release(conn)
