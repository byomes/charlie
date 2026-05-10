# Stage 2: Transcript cleanup and alignment to sermon outline

import argparse
import subprocess
import sys
from pathlib import Path

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"
SYSTEM_PROMPT_FILE = PROMPTS_DIR / "process.md"


def call_claude(user_message: str) -> str:
    """Call claude CLI, piping user_message via stdin and using the process system prompt."""
    cmd = f'claude -p --system-prompt-file "{SYSTEM_PROMPT_FILE}"'
    result = subprocess.run(
        cmd,
        input=user_message,
        capture_output=True,
        text=True,
        encoding="utf-8",
        shell=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"claude CLI exited {result.returncode}:\n{result.stderr.strip()}")
    return result.stdout.strip()


def process(transcript_path: str, outline_path: str | None = None) -> str:
    transcript = Path(transcript_path).resolve()
    if not transcript.exists():
        raise FileNotFoundError(f"Transcript file not found: {transcript}")

    raw_text = transcript.read_text(encoding="utf-8")
    print(f"Transcript:  {transcript.name}  ({len(raw_text)} chars)")

    outline_text: str | None = None
    if outline_path:
        outline = Path(outline_path).resolve()
        if not outline.exists():
            raise FileNotFoundError(f"Outline file not found: {outline}")
        outline_text = outline.read_text(encoding="utf-8")
        print(f"Outline:     {outline.name}")

    if outline_text:
        user_message = (
            "Clean the following raw sermon transcript.\n\n"
            "SERMON OUTLINE — use these section headings to label and organize the transcript:\n"
            f"{outline_text}\n\n"
            f"RAW TRANSCRIPT:\n{raw_text}"
        )
    else:
        user_message = f"Clean the following raw sermon transcript.\n\nRAW TRANSCRIPT:\n{raw_text}"

    print("Sending to Claude (claude CLI)...")

    clean_text = call_claude(user_message)

    output_path = transcript.parent / f"{transcript.stem}-clean.txt"
    output_path.write_text(clean_text, encoding="utf-8")

    print(f"\nDone.  Clean transcript: {output_path}")
    return str(output_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Clean and align a sermon transcript using Claude"
    )
    parser.add_argument("transcript_file", help="Path to the raw transcript .txt file")
    parser.add_argument(
        "outline_file",
        nargs="?",
        default=None,
        help="Optional: sermon outline .txt file for section alignment",
    )
    args = parser.parse_args()
    process(args.transcript_file, args.outline_file)
