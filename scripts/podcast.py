import base64, hashlib, json, os, re, shutil, subprocess, sys, urllib.request, urllib.error
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
API_BASE = "https://generativelanguage.googleapis.com/v1beta/models/"

_BUILTIN_DEFAULTS = {
    "model": "gemini-3.1-flash-tts-preview",
    "voice": "Aoede",
    "wpm": 145,
    "prompt": (
        "Read only the following passage verbatim in a clear, steady, measured documentary voice, "
        "about 145 words per minute with light, natural pauses. No introduction."
    ),
}

def load_defaults():
    cfg = dict(_BUILTIN_DEFAULTS)
    defaults_path = REPO_ROOT / "defaults.json"
    if defaults_path.is_file():
        cfg.update(json.loads(defaults_path.read_text(encoding="utf-8")))
    config_path = REPO_ROOT / "config.json"
    if config_path.is_file():
        user_cfg = json.loads(config_path.read_text(encoding="utf-8"))
        for key in ("voice", "prompt", "wpm"):
            if user_cfg.get(key):
                cfg[key] = user_cfg[key]
    return cfg

DEFAULTS = load_defaults()
MODEL = DEFAULTS["model"]

def digest(data):
    return hashlib.sha256(data).hexdigest()

def get_api_key():
    return os.environ.get("GEMINI_TTS_RAW_KEY") or os.environ.get("GEMINI_API_KEY")

def check():
    if sys.version_info < (3, 10):
        raise SystemExit(f"Python 3.10+ required (found {sys.version.split()[0]})")
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise SystemExit(f"Missing required tool on PATH: {tool}")
    enc = subprocess.check_output(["ffmpeg", "-hide_banner", "-encoders"], text=True)
    if "libmp3lame" not in enc:
        raise SystemExit("FFmpeg is missing libmp3lame encoder")
    flt = subprocess.check_output(["ffmpeg", "-hide_banner", "-filters"], text=True)
    if "loudnorm" not in flt:
        raise SystemExit("FFmpeg is missing loudnorm filter")
    print(f"Toolchain OK: Python {sys.version.split()[0]}, ffmpeg (libmp3lame, loudnorm), ffprobe")
    if shutil.which("pdftotext"):
        print("PDF text extractor OK: pdftotext")
    else:
        print("Optional tool not found: pdftotext (install poppler-utils if extracting PDFs in shell)")
    cfg = load_defaults()
    print(f"TTS defaults: model={cfg['model']}, voice={cfg['voice']}, wpm={cfg['wpm']}")
    headers = {}
    api_key = get_api_key()
    if api_key:
        headers["x-goog-api-key"] = api_key
    req = urllib.request.Request(API_BASE + cfg["model"], headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            info = json.load(resp)
            print(f"Gemini TTS API OK: {info.get('displayName', cfg['model'])} (HTTP {resp.status}, metadata check only)")
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Gemini API check failed (HTTP {e.code}). Set GEMINI_API_KEY (or GEMINI_TTS_RAW_KEY) to a valid Free Tier Gemini API key.") from None

def plan(items, done):
    seen = set(done)
    for row in items:
        length = row.get("length", "medium")
        if length not in ("short", "medium", "long"):
            raise ValueError("Unknown length")
        key = digest(json.dumps([sorted(set(row["sources"])), length,
            " ".join(row.get("focus", "").lower().split()), row.get("revision", 1)],
            ensure_ascii=False).encode())
        yield [key, "skip" if key in seen else "queued"]
        seen.add(key)

def render(folder, voice=None):
    cfg = load_defaults()
    voice = voice or cfg["voice"]
    model = cfg["model"]
    d = Path(folder)
    parts = [x.strip() for x in re.split(r"(?m)^---PART---\s*$",
        (d / "spoken.txt").read_text(encoding="utf-8")) if x.strip()]
    if not parts or any(len(p.split()) > 350 for p in parts):
        raise SystemExit("Split at paragraph boundaries into sections of <=350 words")
    url = API_BASE + model + ":generateContent"
    chunks = []
    for i, p in enumerate(parts):
        prompt = cfg["prompt"] + "\n\n" + p
        body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
            "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}).encode()
        path = d / (digest(model.encode() + body) + ".pcm")
        if not path.exists():
            headers = {"Content-Type": "application/json"}
            api_key = get_api_key()
            if api_key:
                headers["x-goog-api-key"] = api_key
            req = urllib.request.Request(url, body, headers)
            try:
                with urllib.request.urlopen(req, timeout=180) as response:
                    candidate = json.load(response)["candidates"][0]
            except urllib.error.HTTPError as e:
                raise SystemExit("HTTP " + str(e.code) + " at part " + str(i + 1)) from None
            if candidate.get("finishReason") != "STOP":
                raise SystemExit("Incomplete speech")
            audio = candidate["content"]["parts"][0]["inlineData"]
            mime = audio["mimeType"].lower().replace(" ", "")
            if not mime.startswith(("audio/l16", "audio/pcm")) or "rate=24000" not in mime:
                raise SystemExit("Check audio format before decoding")
            data = base64.b64decode(audio["data"], validate=True)
            if len(data) % 2 or not 75 <= len(p.split()) * 60 * 48000 / max(len(data), 1) <= 235:
                raise SystemExit("Check duration of part " + str(i + 1))
            temp = path.with_suffix(".tmp")
            temp.write_bytes(data)
            temp.replace(path)
            print("Checkpoint", path.name, flush=True)
            return
        data = path.read_bytes()
        if not data or len(data) % 2:
            raise SystemExit("Invalid cached part")
        chunks.append(data)
    pcm = (b"\x00" * 12000).join(chunks)
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "s16le", "-ar", "24000",
        "-ac", "1", "-i", "pipe:0", "-af", "loudnorm=I=-19:TP=-2:LRA=9", "-ar", "24000",
        "-ac", "1", "-c:a", "libmp3lame", "-b:a", "64k", str(d / "pending.mp3")], input=pcm, check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(d / "pending.mp3"),
        "-f", "null", "-"], check=True)
    (d / "pending.mp3").replace(d / "episode.mp3")
    print("Rendered", round(len(pcm) / 48000, 1), "seconds")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Usage: podcast.py check | plan | render JOB_DIRECTORY [VOICE]")
    if sys.argv[1] == "check":
        check()
    elif sys.argv[1] == "plan":
        print(json.dumps(list(plan(**json.load(sys.stdin)))))
    elif sys.argv[1] == "render":
        render(*sys.argv[2:])
    else:
        raise SystemExit("Use check, plan, or render")
