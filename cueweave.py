"""Local script comparison. All timestamps are in milliseconds."""
import argparse
import json
import re
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLOCK = r"(\d+):([0-5]\d):([0-5]\d)[,.](\d{3})"


def stamp(ms):
    seconds, ms = divmod(ms, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"


def parse_srt(data):
    def ms(fields):
        h, m, s, f = map(int, fields)
        return ((h * 60 + m) * 60 + s) * 1000 + f
    rows = []
    for block in re.split(r"\n[ \t]*\n+", data.lstrip("\ufeff").replace("\r", "").strip()):
        lines = block.splitlines()
        if lines and lines[0].strip().isdigit():
            lines.pop(0)
        match = re.fullmatch(CLOCK + r"\s*-->\s*" + CLOCK, lines[0].strip() if lines else "")
        if not match or len(lines) < 2:
            raise ValueError(f"字幕第 {len(rows)+1} 段格式不正确 / Invalid SRT block")
        a, b = ms(match.groups()[:4]), ms(match.groups()[4:])
        if a >= b or (rows and a < rows[-1]["start"]):
            raise ValueError("请检查字幕的起止时间和顺序 / Invalid timestamps or order")
        rows.append(dict(start=a, end=b, text=" ".join(lines[1:]).strip()))
    return rows


def srt(rows):
    return "\n\n".join(f"{i}\n{stamp(r['start'])} --> {stamp(r['end'])}\n{r['text']}"
                       for i, r in enumerate(rows, 1)) + "\n"


def norm(s):
    return "".join(c.lower()[0] for c in s if c.isalnum())


def compare(rows, script):
    """Map character offsets to draft spans, retaining omitted phrases at boundaries."""
    script = re.sub(r"[*#_]", "", script)
    ref = norm(script)
    positions = [i for i, c in enumerate(script) if c.isalnum()]
    parts = [norm(row["text"]) for row in rows]
    said = "".join(parts)
    if not ref or not said:
        raise ValueError("需要有文字的稿件和字幕 / Empty draft or subtitles")
    if max(len(ref), len(said)) > 15000:
        raise ValueError("请分段处理，每部分最多 15000 个字母或汉字 / Split into chunks of up to 15,000 characters")
    bounds = [0] * (len(said) + 1)
    extra = {}
    for kind, a, b, x, y in SequenceMatcher(None, said, ref, autojunk=False).get_opcodes():
        if kind == "insert":
            extra[a] = (x, y)
        else:
            for i in range(a, b):
                bounds[i] = x + (i-a) * (y-x) // (b-a)
    bounds[-1] = len(ref)

    def excerpt(x, y):
        if x >= y:
            return ""
        end = positions[y-1] + 1
        while end < len(script) and script[end] in "，。！？、；,.!?;":
            end += 1
        return " ".join(script[positions[x]:end].split())

    result = []
    at = 0
    for index, (row, part) in enumerate(zip(rows, parts)):
        stop = at + len(part)
        left = bounds[at]
        right = extra.get(stop, (bounds[stop],))[0]
        gap = excerpt(*extra[at]) if at in extra and part else ""
        if index == len(parts)-1 and stop in extra:
            right = len(ref)
        target = excerpt(left, right)
        issue = bool(gap or norm(target) != part)
        result.append(dict(row, ref=target, gap=gap, issue=issue))
        at = stop
    return result


def render(rows, script, out, audio=False, lang="zh"):
    obj = dict(rows=compare(rows, script), audio=audio)
    payload = json.dumps(obj, ensure_ascii=False).replace("<", r"\u003c")
    page = (HERE / "review.html").read_text(encoding="utf8")
    if lang == "en":
        from english import translate
        page = translate(page)
    report = out / "review.html"
    report.write_text(page.replace("/*DATA*/null", payload), encoding="utf8")
    (out / "original.srt").write_text(srt(rows), encoding="utf-8-sig")
    return report


def run(media, draft, dest, model=None, lang="zh"):
    script = draft.read_text(encoding="utf-8-sig")
    out = dest / datetime.now().strftime("Review-%Y%m%d-%H%M%S-%f")
    out.mkdir(parents=True, exist_ok=False)
    audio = media.suffix.lower() != ".srt"
    if audio:
        if not model:
            raise ValueError("还需要选择本地语音模型目录 / Choose a model folder")
        from transcribe import recognize
        rows = recognize(media, model, out / "voice.wav", lang)
    else:
        rows = parse_srt(media.read_text(encoding="utf-8-sig"))
    return render(rows, script, out, audio, lang)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path)
    parser.add_argument("draft", type=Path)
    parser.add_argument("--model", type=Path)
    parser.add_argument("--out", type=Path, default=Path.home() / "CueWeave-output")
    parser.add_argument("--lang", choices=["en", "zh"], default="zh")
    args = parser.parse_args()
    print(run(args.media, args.draft, args.out, args.model, args.lang))
