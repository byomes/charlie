# Stage 1: Whisper transcription — produces a raw transcript from sermon audio

import logging
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import LOGS, TRANSCRIPTS_RAW

LOGS.mkdir(parents=True, exist_ok=True)
TRANSCRIPTS_RAW.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=LOGS / "watcher.log",
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

_console = logging.StreamHandler(sys.stdout)
_console.setFormatter(logging.Formatter("%(asctime)s  %(levelname)s  %(message)s", "%Y-%m-%d %H:%M:%S"))
log.addHandler(_console)


def _short_path(path: Path) -> str:
    """Return the 8.3 short path so ffmpeg can open files in folders with spaces."""
    result = subprocess.run(
        ["cmd", "/c", f'for %I in ("{path}") do echo %~sI'],
        capture_output=True,
        text=True,
    )
    short = result.stdout.strip()
    return short if short else str(path)


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: transcribe.py <audio_file>")
        sys.exit(1)

    audio = Path(sys.argv[1]).resolve()

    log.info("Path received (raw): %s", sys.argv[1])
    log.info("Path resolved:       %s", audio)
    log.info("Path exists:         %s", audio.exists())

    if not audio.exists():
        log.error("Audio file not found: %s", audio)
        sys.exit(1)

    log.info("Transcription started: %s", audio.name)

    try:
        import whisper

        model = whisper.load_model("large")
        whisper_path = _short_path(audio)
        log.info("Passing to Whisper:  %s", whisper_path)
        result = model.transcribe(whisper_path)

        today = date.today().isoformat()
        out_name = f"{today}_{audio.stem}_transcript-raw.txt"
        out_path = TRANSCRIPTS_RAW / out_name
        out_path.write_text(result["text"].strip(), encoding="utf-8")

        log.info("Transcription complete: %s", out_path)

    except Exception as e:
        log.error("Transcription failed for %s: %s", audio.name, e)
        sys.exit(1)


if __name__ == "__main__":
    main()
