import argparse
import logging
import signal
import socket
import uuid
from threading import Event, Thread

from app.core.config import PROJECT_ROOT, get_settings
from app.core.logging import configure_logging
from app.db.session import create_database_engine
from app.modules.automation.engine import dispatch_due_schedules


def main() -> None:
    parser = argparse.ArgumentParser(description="Native PostgreSQL fixed-interval scheduler")
    parser.add_argument("--poll-seconds", type=float, default=5)
    args = parser.parse_args()
    if not 1 <= args.poll_seconds <= 60:
        raise SystemExit("--poll-seconds must be between 1 and 60")
    settings = get_settings()
    configure_logging(settings.log_level)
    if settings.database_url is None:
        raise SystemExit("DATABASE_URL is required")
    engine = create_database_engine(settings.database_url)
    stop_file = PROJECT_ROOT / ".runtime" / "state" / "native-scheduler.stop"
    stop_event = Event()
    signal.signal(signal.SIGINT, lambda *_: stop_event.set())
    signal.signal(signal.SIGTERM, lambda *_: stop_event.set())

    def watch_stop_file() -> None:
        while not stop_event.wait(0.5):
            if stop_file.exists():
                stop_event.set()

    Thread(target=watch_stop_file, daemon=True).start()
    scheduler_id = f"scheduler:{socket.gethostname()}:{uuid.uuid4().hex[:12]}"
    backoff = 1.0
    try:
        while not stop_event.is_set():
            try:
                dispatch_due_schedules(engine, scheduler_id)
                backoff = 1.0
                stop_event.wait(args.poll_seconds)
            except Exception as exc:
                logging.getLogger(__name__).warning(
                    "scheduler_database_unavailable", extra={"error_type": type(exc).__name__}
                )
                stop_event.wait(min(backoff, 30.0))
                backoff = min(backoff * 2, 30.0)
    finally:
        engine.dispose()
        stop_file.unlink(missing_ok=True)
        logging.getLogger(__name__).info(
            "automation_runtime_stopped", extra={"component": "scheduler"}
        )


if __name__ == "__main__":
    main()
