# CueWeave · 对稿

[简体中文](README.zh-CN.md) · Local preview · English and Mandarin

**Find where a recording departs from its script. Listen before editing.**

A narrator says “six”, the script says “seven”, and speech recognition sometimes hears “sea sold” for “sea salt”. A spellchecker alone cannot resolve these. CueWeave lines up the draft with timed speech, queues differences and lets the editor choose. The review page works offline.

## Try the fictional bakery example

With Python 3.12, run from this folder. No packages or model needed for SRT input.

```sh
python cueweave.py demo/sample.en.srt demo/draft.en.txt --lang en
```

Open the printed review.html in Chrome or Edge. The fixture deliberately includes three differences across eight subtitles. Check the opening time, fix a word and inspect a skipped sentence. Attach matching local media to listen in SRT mode. The public examples contain text only.

## Work from a recording

1. Use Python 3.12 with Tk. Run `python -m pip install -r requirements.txt` in a virtual environment.
2. Obtain a local multilingual faster-whisper model directory including model.bin and its matching configuration and tokenizer. Models are separate downloads. The app does not fetch one.
3. Run `python app.py`. Pick a recording, UTF-8 script, model folder, output location and language. Choose **Start review**. For subtitle input, leave the model blank.
4. Click a timestamp to listen. Edit the right column, keep it or take the written version. Export SRT before closing. The browser saves your download. Unreviewed lines retain their current text.

```sh
python cueweave.py take.mp4 draft.txt --model /path/to/model --lang en --out reviews
python -m unittest discover -s tests -v
```

## What makes a line appear?

The first audio track goes through local faster-whisper on CPU with word timestamps. Chinese audio output is converted to simplified Chinese with OpenCC. SRT skips recognition entirely. A character alignment ignores punctuation, whitespace and case, then maps edits to time spans and flags possible missing text. No language model judges which side is right. The two languages are separate modes, not translation.

Use short recordings and scripts in reading order. The limit is 15,000 letters or digits per side. Audio is decoded in memory. Repeated phrases, reordered text, reading numbers aloud and different word boundaries can create false alarms. A skipped phrase needs human judgement and possibly a re-recording. Timing is preserved on export, with no attempt to fabricate new timestamps or repair source sync.

## Privacy and contributions

The app writes a new folder per run. Reports contain script excerpts and recognized text. Media mode also writes voice.wav. Keep these files private. There is no upload endpoint, telemetry or automatic cloud processing. Use fictional examples in bug reports. Include language, input format, expected line and actual result. Add a regression test for alignment changes. Never contribute client recordings, real scripts or model weights.

See [maintenance notes](CONTRIBUTING.md). MIT license.
