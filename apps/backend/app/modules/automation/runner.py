import argparse
import logging
import signal
from threading import Event, Thread

from app.core.config import PROJECT_ROOT, get_settings
from app.core.logging import configure_logging
from app.db.session import create_database_engine
from app.modules.automation.engine import run_worker


def main() -> None:
    parser = argparse.ArgumentParser(description="Native PostgreSQL workflow runtime")
    parser.add_argument("component", choices=("worker",))
    parser.add_argument("--poll-seconds", type=float, default=1)
    args = parser.parse_args()
    settings = get_settings()
    configure_logging(settings.log_level)
    if settings.database_url is None:
        raise SystemExit("DATABASE_URL is required")
    engine = create_database_engine(settings.database_url)
    stop_file = PROJECT_ROOT / ".runtime" / "state" / "worker.stop"
    stop_event = Event()
    signal.signal(signal.SIGINT, lambda *_: stop_event.set())
    signal.signal(signal.SIGTERM, lambda *_: stop_event.set())

    def watch_stop_file() -> None:
        while not stop_event.wait(0.5):
            if stop_file.exists():
                stop_event.set()

    Thread(target=watch_stop_file, daemon=True).start()
    try:
        run_worker(engine, poll_seconds=args.poll_seconds, stop_event=stop_event)
    finally:
        engine.dispose()
        stop_file.unlink(missing_ok=True)
        logging.getLogger(__name__).info(
            "automation_runtime_stopped", extra={"component": args.component}
        )


if __name__ == "__main__":
    main()
