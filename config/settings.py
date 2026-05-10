from pathlib import Path

AUDIO_INCOMING    = Path(r"E:\0 - Sermon Audio\incoming")
AUDIO_PROCESSED   = Path(r"E:\0 - Sermon Audio\processed")
AGENT_ROOT        = Path(r"D:\OneDrive\Claude\agents\charlie")
TRANSCRIPTS_RAW   = AGENT_ROOT / "transcripts" / "raw"
TRANSCRIPTS_CLEAN = AGENT_ROOT / "transcripts" / "clean"
OUTPUT            = AGENT_ROOT / "output"
LOGS              = AGENT_ROOT / "logs"

AUDIO_EXTENSIONS  = {".mp3", ".wav"}
