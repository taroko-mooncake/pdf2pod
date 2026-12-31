# pdf2pod — Claude Code Instructions

Follow the full workflow instructions in [`.agents/skills/research-podcast/SKILL.md`](.agents/skills/research-podcast/SKILL.md) and the summary in [`AGENTS.md`](AGENTS.md).

## Quick Reference
- Verify local dependencies and Gemini TTS API key (metadata only, zero TTS quota):
  ```bash
  python3 scripts/podcast.py check
  ```
- Render a prepared job folder containing `spoken.txt` (sections separated by `---PART---`, <=350 words each; reads default voice/pace/prompt from `defaults.json`):
  ```bash
  python3 scripts/podcast.py render jobs/<job_name>
  ```
- Set `GEMINI_API_KEY` in your shell environment (Free Tier Gemini project with no billing). Never commit `config.json`, `.env`, or API keys.
- Connect Google Drive / Google Sheets via Claude's built-in Google Drive connector or a Google Workspace MCP server to pull PDFs and tracker rows directly from Drive (falling back to **Local / Standalone Mode** under `jobs/<job_name>/` for audio rendering or when Drive access is read-only).
