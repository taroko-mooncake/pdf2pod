# pdf2pod — Research Podcast Workflow for Antigravity

Turn research papers, arXiv/DOI links, PDF folders, or a Google Sheets reading tracker into private, single-narrator British English audio essays—with full source verification, independent critical assessment, Google Drive checkpointing, and zero paid TTS fallback.

## What's Inside

```text
.
├── .agents/
│   ├── environment.json                         # Auto-installs ffmpeg & poppler-utils in cloud VMs
│   └── skills/
│       └── research-podcast/
│           ├── SKILL.md                         # Core agent skill (analysis, synthesis, delivery)
│           └── scripts/
│               └── podcast.py                   # Deduplicated batch planner + Gemini TTS / FFmpeg renderer
├── config.example.json                          # Per-user Google Drive & Google Sheets ID template
└── README.md
```

## Prerequisites

1. **Google Antigravity** (Remote Agents enabled)
2. **Google Drive** and **Google Sheets** plugins connected in Antigravity
3. A **Free Tier Gemini API key** from [Google AI Studio](https://aistudio.google.com/apikey):
   - Create it on a dedicated Google Cloud project with **no billing enabled** (Free Tier only).
   - Restrict the key to the **Generative Language API** (`generativelanguage.googleapis.com`).
   - In Antigravity settings, confirm **AI Credit Overages = Never** if you want strict zero-overage spending.

---

## Quickstart (5 Minutes)

### 1. Create your own copy of this repo
Fork or clone this repository (or click **Use this template** if enabled), then attach it to a Google Antigravity project.

Every new cloud conversation in that project automatically runs `.agents/environment.json` to install `ffmpeg` (`libmp3lame`, `loudnorm`, `ffprobe`) and `poppler-utils` (`pdftotext`), and loads the `research-podcast` skill.

### 2. Connect Google Drive and Google Sheets
In Antigravity **Customizations → Plugins** (or when prompted in chat), connect:
- **Google Drive (`gdrive`)**
- **Google Sheets (`gsheets`)**

### 3. Add your Free Tier Gemini API key as a Secret
In Antigravity **Secrets** (or when prompted by the agent—never paste API keys into chat or commit them to Git):
- Recommended variable name: `GEMINI_TTS_RAW_KEY` (or `GEMINI_API_KEY`)
- Host restriction (if using an HTTP/network secret): `generativelanguage.googleapis.com`

> **Note:** `scripts/podcast.py` sends `x-goog-api-key` from `GEMINI_TTS_RAW_KEY` (falling back to `GEMINI_API_KEY`) exclusively to `generativelanguage.googleapis.com`, and also works if your network proxy auto-injects the header. If a proxy-swapped `http_secret` returns `400 API_KEY_INVALID`, save the key as a `raw_secret` named `GEMINI_TTS_RAW_KEY` instead.

### 4. Bootstrap & Dry Run
Open a conversation in your Antigravity project and send:

> Bootstrap and dry run `research-podcast`. Create a fresh private `pdf2pod` Drive folder and native Google Sheet (with `Tracker` and `Queue` tabs) for me, confirm my Gemini project is on Free Tier with no billing, and run read-only verification checks (no speech requests yet).

The agent will:
- Create your private `pdf2pod` folder in My Drive (`Shared: false`).
- Create your native Google Sheet `pdf2pod` with two tabs:
  - **`Tracker`**: columns `Date`, `PDF link`, `Processed` (add paper links here; leave `Processed` blank or `FALSE`)
  - **`Queue`**: operational log tracking batch state, Drive checkpoints, audio/transcript links, and durations
- Save your personal Drive/Sheets IDs to a local, gitignored `config.json`.
- Verify FFmpeg, `pdftotext`, `podcast.py plan`, Drive/Sheets access, and `gemini-3.1-flash-tts-preview` availability without spending any TTS quota.

---

## Everyday Usage

Once bootstrapped, add PDF links to the `Tracker` tab of your `pdf2pod` Google Sheet—or ask the agent directly in chat:

- **Single paper (medium, ~10 min):**
  > Make a podcast from https://arxiv.org/pdf/2206.07697
- **Long synthesis with independent critical assessment (~21 min):**
  > Synthesise these three papers into one long episode: `<url1>`, `<url2>`, `<url3>`
- **Screen a batch before narrating:**
  > Screen the PDFs in my inbox folder for relevance to solid-state battery electrolytes, then generate a short episode for the top two.
- **Adjust length or resume:**
  > Make the last episode shorter.
  > Resume the latest unfinished batch.

---

## Optional: Schedule an Automated Weekly Batch

Scheduled triggers are per-user in Antigravity (they are not stored inside Git). To run an automatic weekly batch from your `Tracker` tab, paste one of the prompts below into Antigravity chat after replacing `<YOUR_TIMEZONE>` (e.g., `America/Los_Angeles` or `Europe/London`) and your IDs from `config.json`:

### Option A: One combined Long synthesis episode per week
```text
/schedule the weekly tracker batch to run every Saturday at 2am (<YOUR_TIMEZONE>) in a fresh conversation. Use Drive folder <DRIVE_FOLDER_ID> and Google Sheet <SPREADSHEET_ID> (tabs Tracker and Queue). Resume any unfinished work from previous batches first. Process all outstanding PDFs in the Tracker tab, generating one combined Long synthesis episode (~21 min). Update each delivered row's Processed cell to TRUE only after verified private Drive delivery. Return a summary with listening links, transcript links, measured duration, and any failures or blocked URLs. If there are no unprocessed papers and no unfinished work, finish immediately. Never use paid API capacity.
```

### Option B: One Medium episode per pending PDF
```text
/schedule the weekly tracker batch to run every Saturday at 2am (<YOUR_TIMEZONE>) in a fresh conversation. Use Drive folder <DRIVE_FOLDER_ID> and Google Sheet <SPREADSHEET_ID> (tabs Tracker and Queue). Resume any unfinished work from previous batches first. Process all outstanding PDFs in the Tracker tab in row order, generating one Medium episode (~10 min) per paper. Update each row's Processed cell to TRUE after its verified delivery. Return a summary with listening links, durations, and any failures. If there are no unprocessed papers and no unfinished work, finish immediately. Never use paid API capacity.
```

---

## Guardrails & Troubleshooting

- **Free Tier daily TTS quota (`HTTP 429`)**: Gemini Free Tier has strict daily and per-minute TTS limits. Each 180–300 word section is checkpointed to your private Drive folder with a SHA-256 hash as soon as it renders. If a long episode hits `HTTP 429` mid-way, the batch pauses cleanly with zero lost progress—just say `resume <batch_id>` once your daily quota resets (or let the next scheduled run finish it).
- **Publisher bot challenges (e.g., Nature / ScienceDirect)**: Some publisher PDF URLs return an HTML anti-bot challenge instead of a PDF. By design, the skill never bypasses CAPTCHAs or bot gates and never narrates an abstract as a full paper—it leaves those rows pending (`Processed = FALSE`). Download the PDF yourself, upload it to your private Drive folder, and paste the Drive link into the `Tracker` tab.
- **Privacy & secrets**: All generated folders, `.mp3` files, transcripts, checkpoints, and sheets stay private (`Shared: false`, owner-only). Never commit `config.json` or any API keys to Git.
