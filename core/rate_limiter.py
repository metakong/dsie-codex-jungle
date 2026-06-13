import logging
from datetime import datetime, timedelta

from core.pocketbase import pb_create_record, pb_get_records, pb_update_record

logger = logging.getLogger("jungle.rate_limiter")

MAX_RUNS = 3
WINDOW_HOURS = 24


async def check_demo_rate_limit(client_ip: str) -> bool:
    """
    Check if the given IP is allowed to run the demo.
    Returns True if allowed, False if rate-limited.
    Fails open if PocketBase is unreachable.
    """
    try:
        records = await pb_get_records(
            "rate_limits",
            f"ip = '{client_ip}'",
        )

        now = datetime.utcnow()
        now_iso = now.isoformat()

        if not records:
            # First run for this IP
            await pb_create_record("rate_limits", {
                "ip": client_ip,
                "run_count": 1,
                "window_start": now_iso,
            })
            return True

        record = records[0]
        window_start_str = record.get("window_start", "")

        try:
            window_start = datetime.fromisoformat(window_start_str)
        except (ValueError, TypeError):
            # Corrupted window_start — reset
            await pb_update_record("rate_limits", record["id"], {
                "run_count": 1,
                "window_start": now_iso,
            })
            return True

        # Check if the window has expired
        if now - window_start > timedelta(hours=WINDOW_HOURS):
            # Reset the window
            await pb_update_record("rate_limits", record["id"], {
                "run_count": 1,
                "window_start": now_iso,
            })
            return True

        # Within the window — check count
        run_count = record.get("run_count", 0)
        if run_count >= MAX_RUNS:
            return False

        # Increment
        await pb_update_record("rate_limits", record["id"], {
            "run_count": run_count + 1,
        })
        return True

    except Exception as e:
        # Fail open — don't break the demo because the DB is down
        logger.warning(f"Rate limiter failed (allowing request): {e}")
        return True
