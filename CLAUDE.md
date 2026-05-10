# Charlie Agent — CLAUDE.md

## What this agent does

Charlie is the CORE pipeline automation agent for Dr. William C.K. Yomes (Bill).
It takes a sermon audio file as input and automates every step of the content
multiplication workflow through to a review-ready web app — no human intervention
in between.

**CORE = Create Once, Repurpose Everywhere.**
One sermon becomes multiple compounding content assets. Bill reviews and approves.
Charlie does the production work.

---

## File System Paths

- **Agent root:**       D:\OneDrive\Claude\agents\charlie\
- **Audio incoming:**   E:\0 - Sermon Audio\incoming\   ← watcher monitors this
- **Audio processed:**  E:\0 - Sermon Audio\processed\  ← files moved here when done
- **Output (drafts):**  D:\OneDrive\Claude\agents\charlie\output\
- **Transcripts:**      D:\OneDrive\Claude\agents\charlie\transcripts\
- **Logs:**             D:\OneDrive\Claude\agents\charlie\logs\
- **Git repo (filed):** https://github.com/byomes/charlie
- **Repo local clone:** D:\OneDrive\Claude\agents\charlie\ (this folder IS the repo)

Other Claude agent projects:
- D:\OneDrive\Claude\agents\  (each agent in its own subfolder)

Site files:
- D:\OneDrive\Claude\sites\

---

## The Pipeline

### Input — Bill does this manually
- Edits the full church service video
- Exports the sermon audio file (.mp3 or .wav)
- Drops the audio file into: E:\0 - Sermon Audio\incoming\
- Optionally drops a sermon outline (.txt or .md) into the same folder
- Watcher detects any file in incoming\ and triggers the pipeline
- When pipeline completes, audio file is moved to E:\0 - Sermon Audio\processed\

### Stage 1 — Transcription
- Detect new audio file in the input folder
- Run Whisper locally to produce a raw transcript
- Output: timestamped raw transcript saved to transcripts\raw\

### Stage 2 — Transcript Processing
- Clean the raw transcript (remove filler words, false starts, repetition)
- Align cleaned transcript to sermon outline if one was provided
- Output: clean, book-ready transcript saved to transcripts\clean\

### Stage 3 — Content Generation
Generate exactly THREE outputs from the cleaned transcript:

1. **Article** (article.md)
   - 800–1200 words
   - Bill's voice — conversational, pastoral, direct
   - Standalone teaching piece, not a sermon transcript
   - Ready for wcky.com publication

2. **Email** (email.md)
   - Under 400 words
   - Standalone teaching drawn from the same sermon material
   - NOT a summary of the article — its own angle on the same content
   - Designed to be shareable by readers with their networks
   - CTA: link to the full article on wcky.com
   - Scheduled via Kit API to send Friday or Saturday of that week

3. **Social Seeds** (social-seeds.md)
   - 3–5 raw ideas or quotes extracted from the sermon
   - Minimal formatting: quote or idea + one line of context
   - No image prompts, no hashtags, no post formatting
   - Handed off to the Curator agent — Charlie does not publish to social

Charlie does NOT generate Subsplash outlines, chapter seed files, image prompts,
or social posts. Those are out of scope.

### Stage 4 — Filing
- All outputs saved to: D:\OneDrive\Claude\agents\charlie\output\YYYY-MM-DD_sermon-slug\
- Committed and pushed to https://github.com/byomes/charlie
- Commit message format: `Charlie: YYYY-MM-DD -- article, email, social-seeds`

### Stage 5 — Review Web App
- All outputs surfaced in a local web app for Bill's review
- Bill reviews each output, edits if needed, approves or rejects
- Nothing publishes without explicit approval

---

## Output File Naming Convention

YYYY-MM-DD_[sermon-slug]_[type].ext

Examples:
  2026-05-04_kingdom-citizen_transcript-raw.txt
  2026-05-04_kingdom-citizen_transcript-clean.md
  2026-05-04_kingdom-citizen_article.md
  2026-05-04_kingdom-citizen_email.md
  2026-05-04_kingdom-citizen_social-seeds.md

---

## Bill's Identity & Context

- **Full name:** Dr. William C.K. Yomes (Dr. Bill Yomes)
- **Role:** Pastor, apologist, author, educator
- **Church:** Catalyst Community Church, Newport/Wilmington, Delaware
- **Author brand:** WCKY (wcky.com)
- **Education platform:** Adelphos Academy (adelphosonline.com)
- **Nonprofit:** Faith Makes Sense (FMS) — Uganda/East Africa pastor training
- **Active book project:** *The Wrong Jesus: When The Worship Is Real But The Jesus Is Wrong*
- **Preaching style:** Verse-by-verse, formative goal, "movements" not points
- **Email platform:** Kit (kit.com) — author/writing list, separate from FMS/Givebutter

---

## Voice & Format Rules

All generated content must follow these rules exactly.

### Writing voice
- Use "we/us/our" — write *with* the audience, never *at* them
- Never default to second-person singular ("you should...")
- Fluid sentences — no staccato rhythm
- Never start a sentence with "And" or "But"
- State theological conclusions plainly — don't gesture at them
- Illustrations must be specific and costly — name the exact question, failure,
  or restoration
- After a hard question lands, add pastoral hope or forward movement — never
  leave a section in the weight alone
- Capitalize He/Him/His when referring to God
- Spell out Bible book names in full always (Matthew not Matt., Revelation not Rev.)
- Sharp theological edge — name the real problem directly

### Draft format
- Section names in ALL CAPS
- All other text in regular case
- Left justified
- No special formatting or markdown headers — Bill handles final design

---

## Tech Stack

- **Transcription:** Whisper (local, open source)
- **Content generation:** Claude Code CLI (claude subprocess, no API key needed)
- **Orchestration:** Python / Claude Code agent
- **File trigger:** OneDrive folder watcher
- **Filing:** Git — outputs committed and pushed to https://github.com/byomes/charlie
- **Email delivery:** Kit API (scheduled send, Friday or Saturday)
- **Review UI:** Local web app (built in this project)

---

## Agent Registry

| Agent     | Status  | Purpose                                           |
|-----------|---------|---------------------------------------------------|
| charlie   | active  | CORE pipeline — sermon → article, email, seeds    |
| curator   | planned | Social calendar — seeds + curation → social posts |

---

## Project File Structure

```
D:\OneDrive\Claude\agents\charlie\    ← agent root AND git repo
  CLAUDE.md                             ← this file
  pipeline/
    watcher.py                          ← OneDrive folder watcher
    transcribe.py                       ← Whisper transcription
    process.py                          ← transcript cleanup + alignment
    generate.py                         ← content generation (claude CLI subprocess)
    file.py                             ← Git commit + push to byomes/charlie
  web/
    app.py                              ← review web app
    templates/
  prompts/
    process.md                          ← system prompt: transcript cleanup
    article.md                          ← system prompt: article generation
    email.md                            ← system prompt: email generation
    social-seeds.md                     ← system prompt: social seeds extraction
  config/
    settings.py                         ← paths and non-secret config
  input/                                ← DO NOT USE — audio lives on E: drive
                                        ←   E:\0 - Sermon Audio\incoming\
  output/                               ← staged outputs by date/sermon
  transcripts/
    raw/
    clean/
  logs/
```

---

## What Requires Bill

- Choosing the sermon start and end point in the video edit
- Providing the sermon outline for Stage 2 alignment (optional but recommended)
- Final review and approval in the web app before anything publishes
- Pastoral voice refinement in drafts if needed

Everything else is Charlie's job.

---

## Project Status

- [x] Pipeline architecture finalized
- [x] Output spec locked — article, email, social seeds
- [x] File paths updated to D:\OneDrive\Claude\
- [x] CLAUDE.md finalized
- [ ] Stage 1 — Whisper transcription (build)
- [ ] Stage 2 — Transcript cleanup (build)
- [ ] Stage 3 — Article generation (build)
- [ ] Stage 3 — Email generation (build)
- [ ] Stage 3 — Social seeds extraction (build)
- [ ] Stage 4 — Git filing (build)
- [ ] Stage 5 — Review web app (build)
- [ ] Kit API integration (build)
