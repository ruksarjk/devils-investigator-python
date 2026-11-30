"""
FocusPy Tutor: Local Web Server & REST API.
Zero external dependencies required (uses Python's standard library + macOS speech fallback).
"""
import atexit
import base64
import csv
import hashlib
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from code_monitor import analyze_live_code, query_gemini_coach
from code_runner import execute_code
from curriculum import get_curriculum_payload
from kokoro_helper import build_enriched_lexicon, normalize_for_kokoro
from retro_audio import build_sfx_bank

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
DATASETS_DIR = os.path.join(BASE_DIR, "datasets")
PROGRESS_PATH = os.path.join(BASE_DIR, "user_progress.json")
SFX_CACHE_DIR = os.path.join(BASE_DIR, ".sfx_cache")


class _RetroAudioEngine:
    """Zero-latency macOS CoreAudio (`afplay`) player for Ace Attorney blips, SFX & 80s Groove."""

    def __init__(self):
        self._lock = threading.Lock()
        self._paths = {}
        self._last_blip_ts = 0.0
        self._bgm_enabled = False
        self._bgm_proc = None
        self._bgm_gen = 0

    def ensure_bank(self) -> dict:
        if not self._paths:
            with self._lock:
                if not self._paths:
                    self._paths = build_sfx_bank(SFX_CACHE_DIR)
        return self._paths

    def play_sfx(self, sound: str, volume: float = 0.85, dry_run: bool = False) -> bool:
        bank = self.ensure_bank()
        wav_path = bank.get(sound)
        if not wav_path or not os.path.isfile(wav_path):
            return False
        if dry_run:
            return True
        afplay_bin = shutil.which("afplay") or "/usr/bin/afplay"
        if not os.path.exists(afplay_bin):
            return False

        now = time.monotonic()
        if sound.startswith("blip_") or sound == "type_tick":
            if now - self._last_blip_ts < 0.058:
                return True
            self._last_blip_ts = now

        vol_str = f"{max(0.05, min(1.5, float(volume))):.2f}"
        try:
            subprocess.Popen(
                [afplay_bin, "-v", vol_str, wav_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return True
        except Exception:
            return False

    def set_bgm(self, enabled: bool, dry_run: bool = False) -> dict:
        bank = self.ensure_bank()
        wav_path = bank.get("groove_80s")
        with self._lock:
            self._bgm_gen += 1
            my_gen = self._bgm_gen
            self._bgm_enabled = bool(enabled)
            if self._bgm_proc is not None and self._bgm_proc.poll() is None:
                try:
                    self._bgm_proc.terminate()
                except Exception:
                    pass
                self._bgm_proc = None

            if not enabled or dry_run or not wav_path:
                return {"ok": True, "enabled": bool(enabled)}

            afplay_bin = shutil.which("afplay") or "/usr/bin/afplay"
            if not os.path.exists(afplay_bin):
                return {"ok": False, "enabled": False}

            def _loop():
                while True:
                    with self._lock:
                        if not self._bgm_enabled or self._bgm_gen != my_gen:
                            break
                        try:
                            proc = subprocess.Popen(
                                [afplay_bin, "-v", "0.42", wav_path],
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL,
                            )
                            self._bgm_proc = proc
                        except Exception:
                            break
                    proc.wait()
                    if proc.returncode in (-15, -9):
                        break

            threading.Thread(target=_loop, daemon=True).start()
            return {"ok": True, "enabled": True}

    def stop_all(self):
        self.set_bgm(False)


_RETRO_AUDIO = _RetroAudioEngine()
atexit.register(_RETRO_AUDIO.stop_all)

_PROGRESS_LOCK = threading.Lock()
_TTS_CACHE = {}
_SPEECH_LOCK = threading.Lock()
_ACTIVE_SPEECH_PROC = None
_SPEECH_GEN_ID = 0

KOKORO_MODEL_DIR = os.path.join(BASE_DIR, "kokoro-en-v0_19")
KOKORO_CACHE_DIR = os.path.join(BASE_DIR, ".voice_cache")

# Single consistent American neural narrator voice across the entire game:
# sid 0 = Kokoro flagship American studio voice ('af' blend)
SINGLE_AMERICAN_VOICE = (0, 0.99)
KOKORO_CHARACTER_PROFILES = {
    "narrator": SINGLE_AMERICAN_VOICE,
    "pip": SINGLE_AMERICAN_VOICE,
    "max": SINGLE_AMERICAN_VOICE,
    "mei": SINGLE_AMERICAN_VOICE,
    "vance": SINGLE_AMERICAN_VOICE,
    "vinny": SINGLE_AMERICAN_VOICE,
}


class _KokoroOpenSourceTts:
    """Local open-source Kokoro-82M neural TTS engine powered by sherpa-onnx."""

    def __init__(self):
        self._init_lock = threading.Lock()
        self._synth_lock = threading.Lock()
        self._tts = None
        self._available = None

    def ensure_loaded(self) -> bool:
        with self._init_lock:
            if self._available is not None:
                return self._available
            model_path = os.path.join(KOKORO_MODEL_DIR, "model.onnx")
            voices_path = os.path.join(KOKORO_MODEL_DIR, "voices.bin")
            tokens_path = os.path.join(KOKORO_MODEL_DIR, "tokens.txt")
            data_dir = os.path.join(KOKORO_MODEL_DIR, "espeak-ng-data")
            if not (os.path.isfile(model_path) and os.path.isfile(voices_path)):
                self._available = False
                return False
            try:
                import sherpa_onnx  # type: ignore

                os.makedirs(KOKORO_CACHE_DIR, exist_ok=True)
                lexicon_path = build_enriched_lexicon(KOKORO_MODEL_DIR)
                cfg = sherpa_onnx.OfflineTtsConfig(
                    model=sherpa_onnx.OfflineTtsModelConfig(
                        kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
                            model=model_path,
                            voices=voices_path,
                            tokens=tokens_path,
                            lexicon=lexicon_path,
                            data_dir=data_dir,
                        ),
                        num_threads=4,
                        provider="cpu",
                    )
                )
                self._tts = sherpa_onnx.OfflineTts(cfg)
                self._sherpa = sherpa_onnx
                self._available = True
                sys.stderr.write("[KokoroTTS] Loaded open-source Kokoro-82M neural voices (Mei, Vance, Pip, Narrator)\n")
                return True
            except Exception as exc:
                sys.stderr.write(f"[KokoroTTS] Unavailable ({exc}), falling back to system voices.\n")
                self._available = False
                return False

    def synthesize_sentence_to_file(self, sentence: str, sid: int, speed: float) -> str:
        norm_sent = normalize_for_kokoro(sentence)
        digest = hashlib.md5(f"{sid}:{speed:.2f}:{norm_sent}".encode("utf-8")).hexdigest()[:16]
        wav_path = os.path.join(KOKORO_CACHE_DIR, f"k_{sid}_{digest}.wav")
        if os.path.isfile(wav_path) and os.path.getsize(wav_path) > 512:
            return wav_path
        with self._synth_lock:
            if os.path.isfile(wav_path) and os.path.getsize(wav_path) > 512:
                return wav_path
            audio = self._tts.generate(norm_sent, sid=sid, speed=speed)
            tmp_path = wav_path + ".tmp"
            self._sherpa.write_wave(tmp_path, audio.samples, audio.sample_rate)
            os.replace(tmp_path, wav_path)
        return wav_path

    def speak(self, text: str, character: str, gen_id: int) -> bool:
        global _ACTIVE_SPEECH_PROC
        if not self.ensure_loaded():
            return False
        afplay_bin = shutil.which("afplay") or "/usr/bin/afplay"
        if not os.path.exists(afplay_bin):
            return False

        sid, base_speed = KOKORO_CHARACTER_PROFILES.get(character, KOKORO_CHARACTER_PROFILES["pip"])
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
        if not sentences:
            return True

        # Pre-synthesize upcoming sentences in parallel while earlier sentence plays
        if len(sentences) > 1:
            def _prefetch():
                for later_sent in sentences[1:]:
                    if _SPEECH_GEN_ID != gen_id:
                        break
                    try:
                        self.synthesize_sentence_to_file(later_sent, sid=sid, speed=base_speed)
                    except Exception:
                        break
            threading.Thread(target=_prefetch, daemon=True).start()

        for sent in sentences:
            if _SPEECH_GEN_ID != gen_id:
                return True
            wav_path = self.synthesize_sentence_to_file(sent, sid=sid, speed=base_speed)
            if _SPEECH_GEN_ID != gen_id:
                return True
            with _SPEECH_LOCK:
                proc = subprocess.Popen(
                    [afplay_bin, wav_path],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                _ACTIVE_SPEECH_PROC = proc
            proc.wait()
            if proc.returncode in (-15, -9) or _SPEECH_GEN_ID != gen_id:
                return True
        return True


_KOKORO_TTS = _KokoroOpenSourceTts()


class _NaturalVoiceDaemon:
    """Persistent Apple `/usr/bin/swift` daemon speaking with Siri Natural Neural Voice (`quality=2`)."""

    def __init__(self):
        self._lock = threading.Lock()
        self._proc = None
        self._next_id = 1
        self._waiters = {}
        self._ready = threading.Event()

    def ensure_started(self):
        with self._lock:
            if self._proc is not None and self._proc.poll() is None:
                return True
            swift_bin = shutil.which("swift") or "/usr/bin/swift"
            script_path = os.path.join(BASE_DIR, "nova_daemon.swift")
            if not (os.path.exists(swift_bin) and os.path.isfile(script_path)):
                return False
            self._ready.clear()
            self._proc = subprocess.Popen(
                [swift_bin, script_path],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=sys.stderr,
                text=True,
                bufsize=1,
            )
            t = threading.Thread(target=self._reader_loop, args=(self._proc,), daemon=True)
            t.start()
        self._ready.wait(timeout=8.0)
        return self._proc is not None and self._proc.poll() is None

    def _reader_loop(self, proc):
        try:
            for raw in proc.stdout:
                line = raw.strip()
                if line == "READY":
                    self._ready.set()
                elif line.startswith("DONE "):
                    try:
                        done_id = int(line.split()[1])
                    except ValueError:
                        continue
                    with self._lock:
                        ev = self._waiters.pop(done_id, None)
                    if ev:
                        ev.set()
        finally:
            self._ready.set()
            with self._lock:
                for ev in self._waiters.values():
                    ev.set()
                self._waiters.clear()

    def speak(self, text: str, character: str = "pip") -> bool:
        if not self.ensure_started():
            return False
        ev = threading.Event()
        with self._lock:
            req_id = self._next_id
            self._next_id += 1
            self._waiters[req_id] = ev
            try:
                payload = json.dumps({"cmd": "speak", "id": req_id, "text": text, "character": character})
                self._proc.stdin.write(payload + "\n")
                self._proc.stdin.flush()
            except Exception:
                self._waiters.pop(req_id, None)
                return False
        ev.wait(timeout=45.0)
        return True

    def stop(self):
        with self._lock:
            if self._proc is not None and self._proc.poll() is None:
                try:
                    self._proc.stdin.write(json.dumps({"cmd": "stop"}) + "\n")
                    self._proc.stdin.flush()
                except Exception:
                    pass


_VOICE_DAEMON = _NaturalVoiceDaemon()


def stop_active_speech():
    """Immediately stop any active Kokoro / Siri / fallback speech playback."""
    global _ACTIVE_SPEECH_PROC, _SPEECH_GEN_ID
    _SPEECH_GEN_ID += 1
    _VOICE_DAEMON.stop()
    with _SPEECH_LOCK:
        proc = _ACTIVE_SPEECH_PROC
        _ACTIVE_SPEECH_PROC = None
        if proc is not None and proc.poll() is None:
            try:
                proc.terminate()
                proc.wait(timeout=0.5)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass


SINGLE_GEMINI_VOICE = ("Sulafat", "warm, clear, natural American coding narrator")
GEMINI_CHARACTER_VOICES = {
    "narrator": SINGLE_GEMINI_VOICE,
    "pip": SINGLE_GEMINI_VOICE,
    "max": SINGLE_GEMINI_VOICE,
    "mei": SINGLE_GEMINI_VOICE,
    "vance": SINGLE_GEMINI_VOICE,
    "vinny": SINGLE_GEMINI_VOICE,
}


def speak_aloud_macos(text: str, rate_multiplier: float = 1.0, character: str = "narrator") -> dict:
    """Speak with one consistent American Kokoro-82M neural voice, falling back to US Samantha if needed."""
    global _ACTIVE_SPEECH_PROC, _SPEECH_GEN_ID
    clean_text = (text or "").strip().lstrip("-")[:1200]
    if not clean_text:
        return {"ok": True, "stopped": False}

    stop_active_speech()
    my_gen = _SPEECH_GEN_ID

    if _KOKORO_TTS.speak(clean_text, character="narrator", gen_id=my_gen):
        return {"ok": True, "stopped": _SPEECH_GEN_ID != my_gen}

    if _VOICE_DAEMON.speak(clean_text, character="narrator"):
        return {"ok": True, "stopped": False}

    say_bin = shutil.which("say") or "/usr/bin/say"
    if not os.path.exists(say_bin):
        raise RuntimeError("macOS speech utility is not available.")

    wpm = max(130, min(320, int(round(182 * float(rate_multiplier)))))
    stop_active_speech()
    with _SPEECH_LOCK:
        proc = subprocess.Popen(
            [say_bin, "-v", "Samantha", "-r", str(wpm), clean_text],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        _ACTIVE_SPEECH_PROC = proc
    proc.wait()
    return {"ok": True, "stopped": proc.returncode in (-15, -9)}


def play_wav_aloud_macos(wav_bytes: bytes, rate_multiplier: float = 1.0) -> dict:
    """Play synthesized WAV bytes (e.g. from Gemini 3.8 TTS) directly via macOS `/usr/bin/afplay`."""
    global _ACTIVE_SPEECH_PROC
    afplay_bin = shutil.which("afplay") or "/usr/bin/afplay"
    if not os.path.exists(afplay_bin) or not wav_bytes:
        return {"ok": False}

    stop_active_speech()
    rate_str = str(max(0.7, min(1.8, float(rate_multiplier))))
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp.write(wav_bytes)
        tmp_path = tmp.name

    try:
        with _SPEECH_LOCK:
            proc = subprocess.Popen(
                [afplay_bin, "-r", rate_str, tmp_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            _ACTIVE_SPEECH_PROC = proc
        proc.wait()
        return {"ok": True, "stopped": proc.returncode in (-15, -9)}
    finally:
        try:
            os.remove(tmp_path)
        except OSError:
            pass


def load_dataset_previews() -> dict:
    previews = {}
    if not os.path.isdir(DATASETS_DIR):
        return previews
    for fname in sorted(os.listdir(DATASETS_DIR)):
        if fname.endswith(".csv"):
            fpath = os.path.join(DATASETS_DIR, fname)
            with open(fpath, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                rows = list(reader)
                if rows:
                    previews[fname] = {
                        "columns": rows[0],
                        "rows": rows[1:6],
                        "total_rows": len(rows) - 1,
                    }
    return previews


def load_progress() -> dict:
    default = {"completed_quests": [], "xp": 0, "streak": 1, "saved_code": {}}
    if os.path.isfile(PROGRESS_PATH):
        try:
            with open(PROGRESS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                default.update(data)
        except Exception:
            pass
    return default


def save_progress(data: dict) -> dict:
    with _PROGRESS_LOCK:
        current = load_progress()
        for key in ("completed_quests", "xp", "streak", "saved_code", "purchased_upgrades",
                    "active_quest", "findings"):
            if key not in data:
                continue
            if data.get("merge_progress") and key == "saved_code":
                current[key].update(data[key])
            elif data.get("merge_progress") and key in ("completed_quests", "purchased_upgrades", "findings"):
                current[key] = list(dict.fromkeys(current.get(key, []) + data[key]))
            else:
                current[key] = data[key]
        with tempfile.NamedTemporaryFile(mode="w", dir=os.path.dirname(PROGRESS_PATH),
                                         encoding="utf-8", delete=False) as f:
            json.dump(current, f, indent=2)
        os.replace(f.name, PROGRESS_PATH)
        return current


def _extract_interaction_audio(data: dict) -> bytes:
    """Extract the last base64-encoded WAV audio block from a Gemini 3.8 TTS Interaction response."""
    audio_b64 = None
    for step in data.get("steps", []):
        if step.get("type") == "model_output":
            for item in step.get("content", []):
                if item.get("type") == "audio" and item.get("data"):
                    audio_b64 = item["data"]
    if not audio_b64:
        raise RuntimeError("Gemini 3.8 TTS response did not include audio output.")
    return base64.b64decode(audio_b64)


def synthesize_gemini_tts(
    api_key: str,
    text: str,
    voice: str = "Sulafat",
    style: str = "warm, upbeat, encouraging ADHD coding coach",
) -> bytes:
    """Synthesize expressive 24 kHz WAV speech using `gemini-3.8-flash-lite-tts` over Interactions API."""
    clean_text = (text or "").strip()[:800]
    if not clean_text:
        return b""

    cache_key = (voice, style, clean_text)
    if cache_key in _TTS_CACHE:
        return _TTS_CACHE[cache_key]

    wav_bytes = None
    try:
        from google import genai  # type: ignore

        client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})
        interaction = client.interactions.create(
            model="gemini-3.8-flash-lite-tts",
            input=[{
                "type": "user_input",
                "content": [{
                    "type": "text",
                    "text": clean_text,
                    "annotations": [{"type": "speech_metadata", "style": style}],
                }],
            }],
            response_format={"type": "audio"},
            generation_config={"speech_config": [{"voice": voice}]},
            store=False,
        )
        if getattr(interaction, "output_audio", None) and interaction.output_audio.data:
            wav_bytes = base64.b64decode(interaction.output_audio.data)
    except ImportError:
        pass

    if wav_bytes is None:
        url = "https://generativelanguage.googleapis.com/v1beta/interactions"
        payload = json.dumps({
            "model": "gemini-3.8-flash-lite-tts",
            "input": [{
                "type": "user_input",
                "content": [{
                    "type": "text",
                    "text": clean_text,
                    "annotations": [{"type": "speech_metadata", "style": style}],
                }],
            }],
            "response_format": {"type": "audio"},
            "generation_config": {"speech_config": [{"voice": voice}]},
            "store": False,
        }).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={
                "x-goog-api-key": api_key,
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            wav_bytes = _extract_interaction_audio(data)

    if len(_TTS_CACHE) >= 64:
        _TTS_CACHE.pop(next(iter(_TTS_CACHE)))
    _TTS_CACHE[cache_key] = wav_bytes
    return wav_bytes


def synthesize_macos_tts(text: str, rate_multiplier: float = 1.0, voice: str = "Samantha") -> bytes:
    """Use macOS `/usr/bin/say` to synthesize spoken WAV bytes and verify non-empty audio frames."""
    say_bin = shutil.which("say") or "/usr/bin/say"
    if not os.path.exists(say_bin):
        raise RuntimeError("macOS 'say' utility is not available on this system.")
    wpm = max(130, min(310, int(round(185 * float(rate_multiplier)))))
    clean_text = (text or "").strip()[:800]
    if not clean_text:
        return b""
    with tempfile.TemporaryDirectory() as tmpdir:
        out_wav = os.path.join(tmpdir, "speech.wav")
        cmd = [say_bin, "-v", voice, "-r", str(wpm), "-o", out_wav, "--data-format=LEI16@22050", clean_text]
        proc = subprocess.run(cmd, capture_output=True, timeout=8)
        if proc.returncode != 0 or not os.path.exists(out_wav):
            cmd_default = [say_bin, "-r", str(wpm), "-o", out_wav, "--data-format=LEI16@22050", clean_text]
            subprocess.run(cmd_default, capture_output=True, timeout=8, check=True)
        with wave.open(out_wav, "rb") as wf:
            if wf.getnframes() == 0:
                raise RuntimeError(
                    "macOS speech synthesis returned 0 audio frames (blocked when server runs in restricted sandbox)."
                )
        with open(out_wav, "rb") as f:
            return f.read()


def handle_api_request(method: str, path: str, body: dict = None) -> tuple:
    """Pure routing helper so tests can exercise every endpoint directly as well as over HTTP."""
    body = body or {}

    if method == "GET" and path == "/api/curriculum":
        payload = get_curriculum_payload()
        payload["datasets"] = load_dataset_previews()
        payload["has_macos_tts"] = os.path.exists("/usr/bin/say")
        payload["has_env_gemini_key"] = bool(os.environ.get("GEMINI_API_KEY"))
        return 200, "application/json", json.dumps(payload).encode("utf-8")

    if method == "GET" and path == "/api/progress":
        return 200, "application/json", json.dumps(load_progress()).encode("utf-8")

    if method == "POST" and path == "/api/progress":
        updated = save_progress(body)
        return 200, "application/json", json.dumps(updated).encode("utf-8")

    if method == "POST" and path == "/api/monitor":
        result = analyze_live_code(
            code=body.get("code", ""),
            cursor_line=int(body.get("cursor_line", 1)),
            quest_id=body.get("quest_id"),
            trigger=body.get("trigger", "pause"),
        )
        return 200, "application/json", json.dumps(result).encode("utf-8")

    if method == "POST" and path == "/api/run":
        result = execute_code(
            code=body.get("code", ""),
            quest_id=body.get("quest_id"),
        )
        return 200, "application/json", json.dumps(result).encode("utf-8")

    if method == "POST" and path == "/api/coach-ai":
        api_key = (body.get("api_key") or os.environ.get("GEMINI_API_KEY") or "").strip()
        if not api_key:
            return 400, "application/json", json.dumps({
                "ok": False,
                "error": "Add a Gemini API key in Voice & AI Settings (or export GEMINI_API_KEY) to chat with Gemini 4 Hydrogen!",
            }).encode("utf-8")
        res = query_gemini_coach(
            api_key=api_key,
            code=body.get("code", ""),
            quest_id=body.get("quest_id", ""),
            question=body.get("question", ""),
            previous_interaction_id=body.get("previous_interaction_id"),
            fast_live_mode=bool(body.get("fast_live_mode", False)),
        )
        return 200, "application/json", json.dumps(res).encode("utf-8")

    if method == "POST" and path == "/api/sfx":
        sound = (body.get("sound") or "").strip()
        vol = float(body.get("volume", 0.85))
        ok = _RETRO_AUDIO.play_sfx(sound, volume=vol, dry_run=bool(body.get("dry_run", False)))
        return 200, "application/json", json.dumps({"ok": ok, "sound": sound}).encode("utf-8")

    if method == "POST" and path == "/api/bgm":
        res = _RETRO_AUDIO.set_bgm(bool(body.get("enabled", False)), dry_run=bool(body.get("dry_run", False)))
        return 200, "application/json", json.dumps(res).encode("utf-8")

    if method == "POST" and path == "/api/tts/stop":
        stop_active_speech()
        _RETRO_AUDIO.set_bgm(False, dry_run=True)
        return 200, "application/json", json.dumps({"ok": True}).encode("utf-8")

    if method == "POST" and path == "/api/tts/speak":
        engine = body.get("engine", "macos")
        api_key = (body.get("api_key") or os.environ.get("GEMINI_API_KEY") or "").strip()
        rate = float(body.get("rate", 1.0))
        text = body.get("text", "")
        character = (body.get("character") or "pip").strip().lower()
        try:
            if (engine == "gemini" or (engine == "auto" and api_key)) and api_key:
                g_voice, g_style = GEMINI_CHARACTER_VOICES.get(character, GEMINI_CHARACTER_VOICES["pip"])
                wav_bytes = synthesize_gemini_tts(
                    api_key=api_key,
                    text=text,
                    voice=g_voice,
                    style=g_style,
                )
                res = play_wav_aloud_macos(wav_bytes, rate_multiplier=rate)
                return 200, "application/json", json.dumps(res).encode("utf-8")
            res = speak_aloud_macos(text=text, rate_multiplier=rate, character=character)
            return 200, "application/json", json.dumps(res).encode("utf-8")
        except Exception as e:
            return 500, "application/json", json.dumps({"ok": False, "error": str(e)}).encode("utf-8")

    if method == "POST" and path == "/api/tts":
        engine = body.get("engine", "auto")
        api_key = (body.get("api_key") or os.environ.get("GEMINI_API_KEY") or "").strip()
        try:
            if (engine == "gemini" or (engine == "auto" and api_key)) and api_key:
                wav_bytes = synthesize_gemini_tts(
                    api_key=api_key,
                    text=body.get("text", ""),
                    voice=body.get("gemini_voice", "Sulafat"),
                )
                return 200, "audio/wav", wav_bytes
            wav_bytes = synthesize_macos_tts(
                text=body.get("text", ""),
                rate_multiplier=float(body.get("rate", 1.0)),
                voice=body.get("voice", "Samantha"),
            )
            return 200, "audio/wav", wav_bytes
        except Exception as e:
            # Graceful fallback to macOS TTS if Gemini TTS encounters a network/key issue
            if engine == "auto" and os.path.exists("/usr/bin/say"):
                try:
                    wav_bytes = synthesize_macos_tts(
                        text=body.get("text", ""),
                        rate_multiplier=float(body.get("rate", 1.0)),
                    )
                    return 200, "audio/wav", wav_bytes
                except Exception:
                    pass
            return 500, "application/json", json.dumps({"error": str(e)}).encode("utf-8")

    return 404, "application/json", json.dumps({"error": "Not found"}).encode("utf-8")


class FocusPyHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        msg = fmt % args
        if "/api/sfx" in msg or "/sfx/" in msg:
            return
        sys.stderr.write(f"[FocusPy] {self.address_string()} - {msg}\n")

    def _send(self, status: int, content_type: str, payload: bytes):
        try:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)
        except (BrokenPipeError, ConnectionResetError):
            # Expected when the browser aborts an in-flight TTS request on Stop
            pass

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/favicon.ico":
            svg = (
                b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
                b'<rect width="32" height="32" rx="8" fill="#0f172a"/>'
                b'<path d="M16 4l10 4v7c0 6.5-4.3 11.8-10 13-5.7-1.2-10-6.5-10-13V8l10-4z" fill="#38bdf8"/>'
                b'</svg>'
            )
            self._send(200, "image/svg+xml", svg)
            return

        if path.startswith("/sfx/"):
            sfx_name = os.path.basename(path)
            bank = _RETRO_AUDIO.ensure_bank()
            key = sfx_name[:-4] if sfx_name.endswith(".wav") else sfx_name
            wav_file = bank.get(key)
            if wav_file and os.path.isfile(wav_file):
                with open(wav_file, "rb") as wf:
                    self._send(200, "audio/wav", wf.read())
                return
            self._send(404, "text/plain", b"Not Found")
            return

        if path.startswith("/api/"):
            status, ctype, payload = handle_api_request("GET", path)
            self._send(status, ctype, payload)
            return

        if path == "/" or path == "":
            path = "/index.html"

        safe_rel = os.path.normpath(path.lstrip("/"))
        if safe_rel.startswith(".."):
            self._send(403, "text/plain", b"Forbidden")
            return

        full_path = os.path.join(STATIC_DIR, safe_rel)
        if os.path.isfile(full_path):
            ctype, _ = mimetypes.guess_type(full_path)
            with open(full_path, "rb") as f:
                data = f.read()
            self._send(200, ctype or "application/octet-stream", data)
        else:
            self._send(404, "text/plain", b"Not Found")

    def do_POST(self):
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            body = json.loads(raw.decode("utf-8"))
        except Exception:
            body = {}
        status, ctype, payload = handle_api_request("POST", parsed.path, body)
        self._send(status, ctype, payload)


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True


DOCKET_BRIEF_TEXT = (
    "Vinny sent a cash tow invoice for claim CLM-802. Chief Mei Lin needs your help checking the email "
    "before Treasury releases the Friday wire. Open the claim and try your first line of Python."
)


def _prewarm_voices():
    if _KOKORO_TTS.ensure_loaded():
        sid, spd = SINGLE_AMERICAN_VOICE
        payload = get_curriculum_payload()
        warm_blocks = [DOCKET_BRIEF_TEXT]
        for q in payload.get("quests", [])[:2]:
            warm_blocks.extend([
                q.get("title", ""),
                q.get("insurance_title", ""),
                q.get("insurance_explain", ""),
                q.get("weapon_name", ""),
                q.get("weapon_explain", ""),
                q.get("story_beat", ""),
                q.get("demo_narration", ""),
            ])
        for block in warm_blocks:
            for sent in re.split(r"(?<=[.!?])\s+", block):
                if sent.strip():
                    try:
                        _KOKORO_TTS.synthesize_sentence_to_file(sent.strip(), sid=sid, speed=spd)
                    except Exception:
                        pass
    else:
        _VOICE_DAEMON.ensure_started()


def run_server(port: int = 8765):
    server = None
    for candidate in range(port, port + 10):
        try:
            server = ReusableThreadingHTTPServer(("127.0.0.1", candidate), FocusPyHandler)
            port = candidate
            break
        except OSError:
            continue
    if server is None:
        raise RuntimeError(f"Could not bind FocusPy server on ports {port}..{port + 9}")
    threading.Thread(target=_RETRO_AUDIO.ensure_bank, daemon=True).start()
    threading.Thread(target=_prewarm_voices, daemon=True).start()
    print(f"\n✨ Devil's Investigator Single-Voice Server running at http://127.0.0.1:{port}\n", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        _RETRO_AUDIO.stop_all()
        print("\nShutting down server.")
        server.server_close()


if __name__ == "__main__":
    chosen_port = int(os.environ.get("PORT", "8766"))
    run_server(chosen_port)
