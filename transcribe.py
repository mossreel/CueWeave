"""Optional local ASR. No credentials, model downloads or external ffmpeg needed."""
import wave
from pathlib import Path


def segments_to_rows(segments, limit=18):
    """Keep word times, split long segments at pauses or punctuation."""
    rows = []
    for seg in segments:
        words = seg.words or [seg]
        group = []
        for word in words:
            token = getattr(word, "word", getattr(word, "text", ""))
            if not token.strip():
                continue
            if group and (word.start - group[-1][1] >= .45 or
                          len("".join(t for _, _, t in group)) + len(token) > limit):
                rows.append(pack(group))
                group = []
            group.append((word.start, word.end, token))
            if token.rstrip().endswith(tuple("。，！？、；.!?,;")) and sum(len(t) for _, _, t in group) >= 6:
                rows.append(pack(group))
                group = []
        if group:
            rows.append(pack(group))
    return rows


def pack(group):
    start = round(group[0][0] * 1000)
    return dict(start=start, end=max(start + 1, round(group[-1][1] * 1000)),
                text="".join(w for _, _, w in group).strip())


def simplify(rows):
    from opencc import OpenCC
    converter = OpenCC("t2s")
    return [dict(row, text=converter.convert(row["text"])) for row in rows]


def recognize(media, model_dir, audio_out, language="zh"):
    from faster_whisper import WhisperModel
    import av
    import numpy as np
    if not (Path(model_dir) / "model.bin").is_file():
        raise ValueError("Select a local faster-whisper model folder containing model.bin")
    sampler = av.AudioResampler(format="fltp", layout="mono", rate=16000)
    with av.open(str(media)) as source:
        if not source.streams.audio:
            raise ValueError("No audio track")
        samples = [f.to_ndarray().ravel() for frame in source.decode(audio=0)
                   for f in sampler.resample(frame)]
        samples.extend(f.to_ndarray().ravel() for f in sampler.resample(None))
    if not samples:
        raise ValueError("Empty audio")
    audio = np.concatenate(samples)
    del samples
    engine = WhisperModel(str(model_dir), device="cpu", compute_type="int8",
                          cpu_threads=4, local_files_only=True)
    segments, _ = engine.transcribe(audio, language=language, beam_size=3,
                                    word_timestamps=True, vad_filter=True,
                                    condition_on_previous_text=False,
                                    initial_prompt="以下是普通话口播的简体中文字幕。" if language == "zh" else None)
    rows = segments_to_rows(segments, 18 if language == "zh" else 58)
    if language == "zh":
        rows = simplify(rows)
    if not rows:
        raise ValueError("No speech detected")
    with wave.open(str(audio_out), "wb") as out:
        out.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
        out.writeframes((audio.clip(-1, .99996) * 32768).astype("<i2").tobytes())
    return rows
