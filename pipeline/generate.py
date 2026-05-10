# Stage 3: Parallel content generation from cleaned transcript

import argparse
import subprocess
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"
OUTPUTS_DIR = Path(__file__).parent.parent / "outputs"

CONTENT_TYPES = {
    "article":       {"prompt_file": "article.md",       "ext": "md"},
    "subsplash":     {"prompt_file": "subsplash.md",      "ext": "txt"},
    "chapter-seed":  {"prompt_file": "chapter-seed.md",   "ext": "md"},
    "social":        {"prompt_file": "social.md",         "ext": "md"},
}


def _call_claude(user_message: str, system_prompt_file: Path) -> str:
    cmd = f'claude -p --system-prompt-file "{system_prompt_file}"'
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


def _generate_one(
    content_type: str,
    config: dict,
    user_message: str,
    sermon_date: str,
    output_dir: Path,
) -> tuple[str, str]:
    """Generate one content type. Returns (content_type, output_path)."""
    prompt_file = PROMPTS_DIR / config["prompt_file"]
    if not prompt_file.exists():
        raise FileNotFoundError(f"Prompt file not found: {prompt_file}")

    output_path = output_dir / f"{sermon_date}-{content_type}.{config['ext']}"

    print(f"  [{content_type}] generating...")
    text = _call_claude(user_message, prompt_file)
    output_path.write_text(text, encoding="utf-8")
    print(f"  [{content_type}] done -> {output_path.name}")

    return content_type, str(output_path)


def generate_all(transcript_path: str, sermon_date: str) -> dict:
    """
    Run all 4 content generations in parallel from a cleaned transcript.

    Returns:
        {
            "succeeded": {content_type: file_path, ...},
            "failed":    {content_type: error_message, ...},
        }
    """
    transcript = Path(transcript_path).resolve()
    if not transcript.exists():
        print(f"Error: transcript file not found: {transcript}")
        sys.exit(1)

    clean_text = transcript.read_text(encoding="utf-8")
    print(f"Transcript:  {transcript.name}  ({len(clean_text)} chars)")

    output_dir = OUTPUTS_DIR / sermon_date
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"Output dir:  {output_dir}")

    user_message = f"Generate content from the following cleaned sermon transcript.\n\nTRANSCRIPT:\n{clean_text}"

    succeeded: dict[str, str] = {}
    failed: dict[str, str] = {}

    print(f"\nGenerating {len(CONTENT_TYPES)} content types in parallel...\n")

    with ThreadPoolExecutor(max_workers=len(CONTENT_TYPES)) as executor:
        futures = {
            executor.submit(
                _generate_one,
                content_type,
                config,
                user_message,
                sermon_date,
                output_dir,
            ): content_type
            for content_type, config in CONTENT_TYPES.items()
        }

        for future in as_completed(futures):
            content_type = futures[future]
            try:
                _, output_path = future.result()
                succeeded[content_type] = output_path
            except Exception:
                error = traceback.format_exc().strip().splitlines()[-1]
                failed[content_type] = error
                print(f"  [{content_type}] FAILED: {error}")

    print(f"\nDone.  Succeeded: {len(succeeded)}  Failed: {len(failed)}")
    if failed:
        print("Failed outputs:")
        for ct, err in failed.items():
            print(f"  {ct}: {err}")

    return {"succeeded": succeeded, "failed": failed}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate content assets from a cleaned sermon transcript"
    )
    parser.add_argument("transcript_file", help="Path to the cleaned transcript .txt file")
    parser.add_argument("sermon_date", help="Sermon date (YYYY-MM-DD) used in output filenames")
    args = parser.parse_args()
    generate_all(args.transcript_file, args.sermon_date)
