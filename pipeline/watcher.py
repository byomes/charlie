# Stage 0: Folder watcher — detects new sermon audio and kicks off the pipeline

import logging
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import AUDIO_EXTENSIONS, AUDIO_INCOMING, AUDIO_PROCESSED, LOGS
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

LOGS.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=LOGS / "watcher.log",
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

# Mirror log output to the console as well
_console = logging.StreamHandler(sys.stdout)
_console.setFormatter(logging.Formatter("%(asctime)s  %(levelname)s  %(message)s", "%Y-%m-%d %H:%M:%S"))
log.addHandler(_console)

TRANSCRIBE = Path(__file__).parent / "transcribe.py"


def _wait_for_stable(path: Path, checks: int = 3, interval: float = 1.0) -> bool:
    """Return True once the file size stops changing (file finished copying)."""
    prev = -1
    for _ in range(checks):
        try:
            size = path.stat().st_size
        except FileNotFoundError:
            return False
        if size == prev and size > 0:
            return True
        prev = size
        time.sleep(interval)
    return prev > 0


class AudioHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        path = Path(event.src_path)
        if path.suffix.lower() not in AUDIO_EXTENSIONS:
            return

        if not _wait_for_stable(path):
            log.warning("File disappeared or stayed empty — skipping: %s", path.name)
            return

        log.info("Detected: %s", path.name)

        result = subprocess.run(
            ["py", "-3.11", str(TRANSCRIBE), str(path.resolve())],
            capture_output=True,
            text=True,
        )

        if result.returncode == 0:
            AUDIO_PROCESSED.mkdir(parents=True, exist_ok=True)
            dest = AUDIO_PROCESSED / path.name
            path.rename(dest)
            log.info("Moved to processed: %s", path.name)
        else:
            error = (result.stderr or result.stdout).strip()
            log.error("transcribe.py failed for %s — leaving in incoming\n%s", path.name, error)


def watch() -> None:
    if not AUDIO_INCOMING.exists():
        log.error("Incoming folder not found: %s", AUDIO_INCOMING)
        sys.exit(1)

    handler = AudioHandler()
    observer = Observer()
    observer.schedule(handler, str(AUDIO_INCOMING), recursive=False)
    observer.start()

    log.info("Watcher started — monitoring: %s", AUDIO_INCOMING)

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        log.info("Watcher stopped.")

    observer.join()


if __name__ == "__main__":
    watch()
