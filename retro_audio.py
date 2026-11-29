"""
Retro 1980s & Ace Attorney Style Audio Synthesizer (Pure Python Standard Library).
Generates crisp 44.1 kHz 16-bit WAV sound effects (character pitch blips, gavel slam,
target radar lock, cash register cha-ching, gentle typo tap) and a smooth, laid-back
1980s Devil's Attorney style FM electric-piano + bass groove loop.
"""
import math
import os
import random
import struct
import wave

SAMPLE_RATE = 44100


def _clamp16(val: float) -> int:
    v = max(-1.0, min(1.0, val))
    return int(v * 32767.0)


def _write_wav(path: str, samples: list):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with wave.open(tmp, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        packed = struct.pack(f"<{len(samples)}h", *(_clamp16(s) for s in samples))
        wf.writeframes(packed)
    os.replace(tmp, path)


def _tri(phase: float) -> float:
    p = phase % 1.0
    return 4.0 * p - 1.0 if p < 0.5 else 3.0 - 4.0 * p


def _pulse(phase: float, duty: float = 0.35) -> float:
    return 1.0 if (phase % 1.0) < duty else -1.0


def _synth_blip(f0: float, f1: float, dur: float, wave_kind: str = "tri", vol: float = 0.24) -> list:
    n = int(SAMPLE_RATE * dur)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / n
        freq = f0 + (f1 - f0) * t
        phase += freq / SAMPLE_RATE
        # Smooth attack + exponential release so blips never click
        env = min(1.0, i / (SAMPLE_RATE * 0.004)) * math.exp(-4.2 * t)
        if wave_kind == "pulse":
            sig = 0.55 * _pulse(phase, 0.32) + 0.45 * math.sin(2 * math.pi * phase)
        elif wave_kind == "bell":
            sig = math.sin(2 * math.pi * phase + 0.8 * math.sin(4 * math.pi * phase) * math.exp(-3 * t))
        else:
            sig = 0.7 * _tri(phase) + 0.3 * math.sin(2 * math.pi * phase)
        out.append(sig * env * vol)
    return out


def _synth_target_lock() -> list:
    # Two-step crisp radar lock (D5 -> A5)
    part1 = _synth_blip(587.33, 620.0, 0.065, "bell", vol=0.25)
    gap = [0.0] * int(SAMPLE_RATE * 0.018)
    part2 = _synth_blip(880.0, 932.0, 0.11, "bell", vol=0.28)
    return part1 + gap + part2


def _synth_gavel_objection() -> list:
    # Wooden gavel double-knock + heroic 1980s brass synth chord (C4-E4-G4-B4-D5)
    dur = 0.72
    n = int(SAMPLE_RATE * dur)
    rng = random.Random(1986)
    chord_freqs = (261.63, 329.63, 392.00, 493.88, 587.33)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        # Knock 1 at t=0.0, Knock 2 at t=0.11
        wood = 0.0
        for kt in (0.0, 0.11):
            dt = t - kt
            if 0.0 <= dt < 0.09:
                pitch = 190.0 * math.exp(-28.0 * dt) + 75.0
                thud = math.sin(2 * math.pi * pitch * dt) * math.exp(-38.0 * dt)
                crack = (rng.random() * 2 - 1) * math.exp(-95.0 * dt) * 0.45
                wood += (thud * 0.85 + crack) * 0.48
        # Warm 80s brass chord swelling right on the second gavel hit
        brass = 0.0
        if t >= 0.10:
            ct = t - 0.10
            env = min(1.0, ct / 0.025) * math.exp(-3.4 * ct)
            for idx, cf in enumerate(chord_freqs):
                detune = cf * (1.0 + (idx - 2) * 0.0018)
                brass += (_tri(detune * ct) * 0.6 + _pulse(cf * ct, 0.4) * 0.25)
            brass = (brass / len(chord_freqs)) * env * 0.36
        out.append(wood + brass)
    return out


def _synth_cash_chaching() -> list:
    # Crisp two-chime FM cash register bell (B5 -> E6 shimmer)
    dur = 0.58
    n = int(SAMPLE_RATE * dur)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        val = 0.0
        for start, base_f in ((0.0, 987.77), (0.085, 1318.51)):
            dt = t - start
            if dt >= 0.0:
                env = min(1.0, dt / 0.003) * math.exp(-5.5 * dt)
                mod = math.sin(2 * math.pi * (base_f * 2.0) * dt) * 1.4 * math.exp(-12.0 * dt)
                bell = math.sin(2 * math.pi * base_f * dt + mod)
                overtone = 0.35 * math.sin(2 * math.pi * (base_f * 3.0) * dt) * math.exp(-14.0 * dt)
                val += (bell + overtone) * env * 0.28
        out.append(val)
    return out


def _synth_gentle_nudge() -> list:
    # Soft warm marimba two-note tap (G4 -> E4)
    p1 = _synth_blip(392.0, 392.0, 0.085, "tri", vol=0.20)
    p2 = _synth_blip(329.63, 329.63, 0.12, "tri", vol=0.18)
    return p1 + p2


def _synth_80s_groove_loop() -> list:
    """
    Smooth 1980s Devil's Attorney style nocturnal funk-synth loop (8 bars at 108 BPM = ~17.78s).
    Features warm analog synth bass, Rhodes FM electric piano chords, soft brushed hats, and mellow lead motif.
    Kept at a comfortable background mix (~0.17 peak) so coding stays effortless and focused.
    """
    bpm = 108.0
    beat_sec = 60.0 / bpm
    step_sec = beat_sec / 4.0  # 16th-note grid
    total_steps = 128  # 8 bars * 16 steps
    total_samples = int(round(total_steps * step_sec * SAMPLE_RATE))
    buf = [0.0] * total_samples

    # Progression: Am9 -> Fmaj7 -> Dm9 -> E7sus4 / E7 (2 bars each = 32 steps each)
    chords = [
        (220.00, 261.63, 329.63, 392.00, 493.88),  # Am9
        (174.61, 220.00, 261.63, 329.63, 392.00),  # Fmaj7
        (146.83, 220.00, 261.63, 329.63, 349.23),  # Dm9
        (164.81, 220.00, 293.66, 329.63, 392.00),  # E7sus4
        (164.81, 207.65, 246.94, 329.63, 392.00),  # E7 (last bar turnaround)
    ]

    # Syncopated 80s synth-bass root multipliers per 16-step bar
    bass_pattern = [
        (0, 1.0, 2.5), (3, 1.0, 1.2), (6, 2.0, 1.5), (8, 1.0, 2.5),
        (11, 1.5, 1.2), (12, 1.0, 1.8), (14, 2.0, 1.5),
    ]
    bass_roots = [55.00, 55.00, 43.65, 43.65, 73.42, 73.42, 82.41, 82.41]

    # Cool sparse 80s synth bell melody notes: (global_step, freq, length_steps)
    melody = [
        (2, 659.25, 3), (6, 587.33, 2), (9, 523.25, 4), (14, 493.88, 3),
        (34, 523.25, 3), (38, 659.25, 3), (42, 587.33, 5),
        (66, 587.33, 3), (70, 523.25, 2), (73, 440.00, 5),
        (98, 493.88, 3), (102, 523.25, 3), (106, 587.33, 4), (112, 659.25, 6),
    ]

    def _mix_in(start_idx: int, chunk: list):
        limit = len(buf)
        for j, sample in enumerate(chunk):
            pos = (start_idx + j) % limit
            buf[pos] += sample

    # 1. Electric Piano Chords (struck gently on beat 1 and syncopated "and of 2" of each bar)
    for bar in range(8):
        chord = chords[4] if bar == 7 else chords[bar // 2]
        for sub_step, dur_beats, vel in ((0, 2.4, 0.085), (6, 2.8, 0.072), (12, 1.6, 0.055)):
            s_idx = int((bar * 16 + sub_step) * step_sec * SAMPLE_RATE)
            n_samp = int(dur_beats * beat_sec * SAMPLE_RATE)
            chunk = []
            for i in range(n_samp):
                t = i / SAMPLE_RATE
                env = min(1.0, t / 0.012) * math.exp(-1.9 * t)
                sig = 0.0
                for cf in chord:
                    mod = 0.45 * math.sin(2 * math.pi * (cf * 2.0) * t) * math.exp(-6.0 * t)
                    sig += math.sin(2 * math.pi * cf * t + mod)
                chunk.append((sig / len(chord)) * env * vel)
            _mix_in(s_idx, chunk)

    # 2. Punchy Warm 80s Analog Synth Bass
    for bar in range(8):
        root = bass_roots[bar]
        for st, mult, dur_steps in bass_pattern:
            freq = root * mult
            s_idx = int((bar * 16 + st) * step_sec * SAMPLE_RATE)
            n_samp = int(dur_steps * step_sec * SAMPLE_RATE)
            chunk = []
            for i in range(n_samp):
                t = i / SAMPLE_RATE
                env = min(1.0, t / 0.006) * math.exp(-5.5 * t)
                fundamental = math.sin(2 * math.pi * freq * t)
                sub_tri = _tri(freq * t) * 0.55
                pluck = math.sin(2 * math.pi * (freq * 2.0) * t) * math.exp(-14.0 * t) * 0.35
                chunk.append((fundamental * 0.65 + sub_tri + pluck) * env * 0.13)
            _mix_in(s_idx, chunk)

    # 3. Soft 80s Drum Machine (warm kick on 1 & 3, crisp rim/snare on 2 & 4, light 8th hi-hat)
    rng = random.Random(808)
    for step in range(total_steps):
        s_idx = int(step * step_sec * SAMPLE_RATE)
        in_bar = step % 16
        # Kick on 0, 8, and light ghost on 10
        if in_bar in (0, 8, 10):
            k_vel = 0.13 if in_bar in (0, 8) else 0.07
            kn = int(0.16 * SAMPLE_RATE)
            kchunk = []
            for i in range(kn):
                t = i / SAMPLE_RATE
                kf = 115.0 * math.exp(-26.0 * t) + 46.0
                kchunk.append(math.sin(2 * math.pi * kf * t) * math.exp(-16.0 * t) * k_vel)
            _mix_in(s_idx, kchunk)
        # Soft gated snare/rim on 4 and 12
        if in_bar in (4, 12):
            sn = int(0.13 * SAMPLE_RATE)
            schunk = []
            for i in range(sn):
                t = i / SAMPLE_RATE
                body = math.sin(2 * math.pi * 185.0 * t) * math.exp(-28.0 * t) * 0.5
                snap = (rng.random() * 2 - 1) * math.exp(-24.0 * t) * 0.5
                schunk.append((body + snap) * 0.085)
            _mix_in(s_idx, schunk)
        # Brushed 8th-note hi-hat
        if in_bar % 2 == 0:
            hn = int(0.045 * SAMPLE_RATE)
            hvel = 0.032 if in_bar % 4 == 2 else 0.020
            hchunk = [(rng.random() * 2 - 1) * math.exp(-65.0 * (i / SAMPLE_RATE)) * hvel for i in range(hn)]
            _mix_in(s_idx, hchunk)

    # 4. Smooth Nocturnal Lead Motif
    for st, freq, length_steps in melody:
        s_idx = int(st * step_sec * SAMPLE_RATE)
        n_samp = int(length_steps * step_sec * SAMPLE_RATE)
        chunk = []
        for i in range(n_samp):
            t = i / SAMPLE_RATE
            vib = 1.0 + 0.003 * math.sin(2 * math.pi * 5.2 * t)
            env = min(1.0, t / 0.018) * math.exp(-2.6 * t)
            sig = 0.65 * math.sin(2 * math.pi * freq * vib * t) + 0.35 * _tri(freq * t)
            chunk.append(sig * env * 0.075)
        _mix_in(s_idx, chunk)

    return buf


def build_sfx_bank(cache_dir: str) -> dict:
    """Ensure all retro SFX and 80s groove WAVs exist on disk and return {name: wav_path}."""
    os.makedirs(cache_dir, exist_ok=True)
    specs = {
        "blip_max": lambda: _synth_blip(152.0, 162.0, 0.052, "tri", vol=0.23),
        "blip_rival": lambda: _synth_blip(242.0, 218.0, 0.050, "pulse", vol=0.19),
        "blip_mei": lambda: _synth_blip(315.0, 330.0, 0.050, "tri", vol=0.21),
        "blip_pip": lambda: _synth_blip(466.16, 554.37, 0.048, "bell", vol=0.20),
        "type_tick": lambda: _synth_blip(720.0, 520.0, 0.024, "tri", vol=0.11),
        "target_lock": _synth_target_lock,
        "gavel_slam": _synth_gavel_objection,
        "cash_chaching": _synth_cash_chaching,
        "alert_nudge": _synth_gentle_nudge,
        "groove_80s": _synth_80s_groove_loop,
    }
    paths = {}
    for name, builder in specs.items():
        wav_path = os.path.join(cache_dir, f"{name}.wav")
        if not (os.path.isfile(wav_path) and os.path.getsize(wav_path) > 256):
            _write_wav(wav_path, builder())
        paths[name] = wav_path
    return paths
