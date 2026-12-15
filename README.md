# pdf2pod — AI Research Podcast Workflow

Turn research papers, arXiv/DOI links, local PDF folders, or a Google Sheets reading tracker into private, single-narrator British English audio essays—with source-verified evidence ledgers, optional independent critical assessment, resumable audio checkpoints, and **Free Tier Gemini TTS** narration.

Works with **any AI assistant** for paper analysis and script writing (**Claude / Claude Code**, **ChatGPT / OpenAI Codex**, **Google Antigravity**, **Cursor**, **Gemini CLI**, or web chat UIs), while using a Free Tier **Gemini API key** solely for text-to-speech (`gemini-3.1-flash-tts-preview`) via a zero-dependency Python script.

---

## Repository Layout

```text
.
├── AGENTS.md                                    # Universal agent entrypoint (Codex, Cursor, Antigravity, etc.)
├── CLAUDE.md                                    # Claude Code automatic entrypoint
├── scripts/
│   └── podcast.py                               # Zero-dependency planner + Gemini TTS / FFmpeg renderer
├── .agents/
│   ├── environment.json                         # Auto-installs ffmpeg & poppler-utils in cloud VMs
│   └── skills/
│       └── research-podcast/
│           └── SKILL.md                         # Full editorial, verification, batch & tracker runbook
├── config.example.json                          # Optional per-user Google Drive & Google Sheets IDs
└── README.md
```

---

## Prerequisites

1. **Any AI assistant** (Claude, ChatGPT, Codex, Antigravity, Cursor, etc.) to read PDFs and write the verified script.
2. **A Free Tier Gemini API key** from [Google AI Studio](https://aistudio.google.com/apikey) (used **only** for TTS narration):
   - Create it on a dedicated Google Cloud project with **no billing enabled** (Free Tier only).
   - Restrict the key to the **Generative Language API** (`generativelanguage.googleapis.com`).
3. **Python 3.10+** and **FFmpeg** (with `libmp3lame`, `loudnorm`, and `ffprobe`), plus optional `pdftotext` (`poppler-utils`):
   - **macOS (Homebrew):** `brew install ffmpeg poppler`
   - **Ubuntu / Debian:** `sudo apt-get update && sudo apt-get install -y ffmpeg poppler-utils`
   - **Google Antigravity Cloud:** installed automatically by `.agents/environment.json`.

---

## Quickstart by AI Tool

### 1. Claude Code / OpenAI Codex / Cursor / Gemini CLI (Local Repo)

1. Clone this repository and open it in your AI coding tool (`CLAUDE.md` and `AGENTS.md` are discovered automatically).
2. Export your Free Tier Gemini API key in your shell (never commit it to Git):
   ```bash
   export GEMINI_API_KEY="your-free-tier-gemini-api-key"
   ```
3. Verify your local toolchain and Gemini TTS access (metadata-only check, **zero TTS quota spent**):
   ```bash
   python3 scripts/podcast.py check
   ```
4. Ask your AI assistant:
   > Follow `.agents/skills/research-podcast/SKILL.md` in Local Mode. Read `https://arxiv.org/pdf/2206.07697`, build the evidence ledger and verified medium script in `jobs/mace/`, and render `episode.mp3` with `python3 scripts/podcast.py render jobs/mace Kore`.

### 2. Claude.ai / ChatGPT Web (with Google Drive Connector or File Upload)

1. Connect **Google Drive** in Claude or ChatGPT settings (so it can read your `pdf2pod` Drive folder and `Tracker` Google Sheet directly), **or** upload your PDF(s) directly in chat alongside `.agents/skills/research-podcast/SKILL.md`.
2. Ask Claude or ChatGPT:
   > Follow the attached `SKILL.md` (Write for the ear + Verify before narration). Read the pending PDFs from my `pdf2pod` Google Drive folder / `Tracker` sheet (or the attached PDFs) and produce an `evidence_ledger.md`, `transcript.md`, and a clean `spoken.txt` (sections of 180–300 words separated by `---PART---`, no links or markdown).
3. Save the generated `spoken.txt` locally into a folder such as `jobs/my-paper/spoken.txt` (or let a write-capable Drive/MCP integration save it directly) and render the MP3 with your Free Tier Gemini API key:
   ```bash
   export GEMINI_API_KEY="your-free-tier-gemini-api-key"
   while [ ! -f jobs/my-paper/episode.mp3 ]; do
     python3 scripts/podcast.py render jobs/my-paper Kore || break
     sleep 22
   done
   ```
   If you hit a Free Tier daily quota limit (`HTTP 429`), every completed `.pcm` part is already saved—re-run the exact same loop after your quota resets and it resumes from the first missing part.

### 3. Google Antigravity (Cloud Agents + Full Drive & Sheets Read/Write)

1. Attach a fork/copy of this repo to an Antigravity project (`.agents/environment.json` auto-installs `ffmpeg` and `poppler-utils`, and `.agents/skills/research-podcast/SKILL.md` loads automatically).
2. Connect the **Google Drive (`gdrive`)** and **Google Sheets (`gsheets`)** plugins in **Customizations → Plugins**.
3. Save your Free Tier Gemini API key in Antigravity **Secrets** as `GEMINI_TTS_RAW_KEY` (or `GEMINI_API_KEY`, host `generativelanguage.googleapis.com`).
4. Run a one-time bootstrap & dry run in chat:
   > Bootstrap and dry run `research-podcast`. Create a private `pdf2pod` Drive folder and native Google Sheet (with `Tracker` and `Queue` tabs), confirm my Gemini project is Free Tier without billing, and run read-only checks.

---

## Everyday Prompt Examples

Works across Claude, ChatGPT, Codex, and Antigravity:

- **Single paper (~10 min Medium):**
  > Make a medium podcast from `https://arxiv.org/pdf/2206.07697`
- **Multi-paper synthesis with independent critical assessment (~21 min Long):**
  > Synthesise these three papers into one long episode: `<url1>`, `<url2>`, `<url3>`
- **Screen papers first before spending TTS quota:**
  > Screen these five PDFs for relevance to solid-state electrolytes and rank them; stop before narration until I pick which ones to render.
- **Change depth or resume:**
  > Make the last episode shorter.
  > Resume the latest unfinished batch.

---

## Google Drive & Native Google Sheets Tracker (Cross-Platform)

Claude, ChatGPT, and Google Antigravity can all connect to Google Drive to read PDFs and your `pdf2pod` Google Sheet:

| Platform | Drive / Sheets Connection | Capabilities |
|---|---|---|
| **Claude / Claude Code** | Built-in **Google Drive** connector or **Google Workspace MCP** | Read PDFs & `Tracker` rows via connector; full upload & `Processed = TRUE` writeback with a write-enabled MCP server (or save locally if read-only) |
| **ChatGPT / Codex** | Built-in **Google Drive** connector or **Google Workspace MCP** | Read PDFs & `Tracker` rows via connector; full upload & `Processed = TRUE` writeback with a write-enabled MCP server (or save locally if read-only) |
| **Google Antigravity** | Built-in **`gdrive` & `gsheets`** OAuth plugins | End-to-end cloud read/write: binary `.mp3`/`.pcm` checkpoint upload, private permissions verification, `Queue` logging, and `Processed = TRUE` updates |

Create one native Google Sheet (`pdf2pod`) inside your private `pdf2pod` Drive folder with two tabs:
- **`Tracker`**: `Date | PDF link | Processed` (paste links here; leave `Processed` blank or `FALSE`)
- **`Queue`**: operational log for batch state, checkpoint folders, durations, and private deliverable links

Store your personal IDs in a local, gitignored `config.json` (copied from `config.example.json`).

### Automated Weekly Schedule
If your platform supports scheduled tasks (Antigravity `/schedule`, ChatGPT scheduled tasks, Claude scheduled routines, or local `cron`), you can trigger the weekly batch automatically. For Antigravity, paste one of these prompts after filling in `<YOUR_TIMEZONE>`, `<DRIVE_FOLDER_ID>`, and `<SPREADSHEET_ID>`:

- **One combined Long synthesis episode per week:**
  ```text
  /schedule the weekly tracker batch to run every Saturday at 2am (<YOUR_TIMEZONE>) in a fresh conversation. Use Drive folder <DRIVE_FOLDER_ID> and Google Sheet <SPREADSHEET_ID> (tabs Tracker and Queue). Resume any unfinished work from previous batches first. Process all outstanding PDFs in the Tracker tab, generating one combined Long synthesis episode (~21 min). Update each delivered row's Processed cell to TRUE only after verified private Drive delivery. Return a summary with listening links, transcript links, measured duration, and any failures or blocked URLs. If there are no unprocessed papers and no unfinished work, finish immediately. Never use paid API capacity.
  ```
- **One Medium episode per pending PDF:**
  ```text
  /schedule the weekly tracker batch to run every Saturday at 2am (<YOUR_TIMEZONE>) in a fresh conversation. Use Drive folder <DRIVE_FOLDER_ID> and Google Sheet <SPREADSHEET_ID> (tabs Tracker and Queue). Resume any unfinished work from previous batches first. Process all outstanding PDFs in the Tracker tab in row order, generating one Medium episode (~10 min) per paper. Update each row's Processed cell to TRUE after its verified delivery. Return a summary with listening links, durations, and any failures. If there are no unprocessed papers and no unfinished work, finish immediately. Never use paid API capacity.
  ```

*(For Claude Code, Codex, or local servers, you can trigger the same prompt on a weekly `cron` / `launchd` schedule or via your platform's scheduled tasks.)*

---

## Guardrails & Troubleshooting

- **Free Tier quota (`HTTP 429`)**: Gemini Free Tier has strict per-minute and daily TTS request caps. `scripts/podcast.py` caches each rendered `---PART---` as a hash-keyed `.pcm` file so you can pause on `429` and resume after reset without regenerating completed parts.
- **API key errors (`HTTP 400 API_KEY_INVALID` / `403`)**: `scripts/podcast.py` reads `GEMINI_TTS_RAW_KEY` first, then `GEMINI_API_KEY`, and sends it only to `generativelanguage.googleapis.com`. Run `python3 scripts/podcast.py check` to test authentication without spending TTS quota. In cloud environments where a proxy-swapped HTTP secret isn't injected on `x-goog-api-key`, use a raw secret named `GEMINI_TTS_RAW_KEY`.
- **Publisher anti-bot gates (e.g., Nature / ScienceDirect)**: Some publisher PDF URLs return an HTML challenge instead of a PDF. The workflow never bypasses CAPTCHAs or bot checks and never narrates an abstract as a full paper—download the PDF manually and pass the local file or private Drive link instead.
- **Privacy & secrets**: Never commit `config.json`, `.env`, or API keys to Git. All generated Drive files remain private (`Shared: false`).
