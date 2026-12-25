# SVG Video

Create a Persian explainer from a short brief, a source article or a script using editable SVG animation and local Ganji speech.
The user chooses the look for each production.
The included shadow study uses a warm paper palette to demonstrate how the position of the sun controls the length of a shadow.

## Try it in Codex

Copy the repository into your skills directory and start a fresh session.

```sh
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
git clone https://github.com/prp-e/svg-video.git "${CODEX_HOME:-$HOME/.codex}/skills/svg-video"
cd "${CODEX_HOME:-$HOME/.codex}/skills/svg-video"
```

Example request

> Use $svg-video to explain how a sundial works in 30 seconds with Persian Ganji narration, botanical ink drawings, cream paper, slow camera moves and a matching Instagram cover.

If you omit the aesthetic, the skill asks for your direction before creating artwork.
You can also explicitly delegate the choice to the assistant.

## Install the renderer

Use Python 3.12 with FFmpeg and FFprobe on your PATH, including the libx264 and AAC encoders.
The following commands assume a POSIX shell in the cloned repository.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
mkdir -p "$HOME/.cache/svg-video"
python -m piper_tts.download_voices --download-dir "$HOME/.cache/svg-video" fa_IR-ganji-medium
```

Ganji runs locally after setup and needs both the ONNX file and the matching .onnx.json file beside it.
Review the [Ganji model information](https://huggingface.co/rhasspy/piper-voices/tree/main/fa/fa_IR/ganji/medium) for its usage terms.
The repository contains no voice weights or personal voice samples.
Install [Vazirmatn](https://github.com/rastikerdar/vazirmatn) for the example lettering or choose a Persian-capable font for your project.

## Run the shadow study

```sh
MODEL="$HOME/.cache/svg-video/fa_IR-ganji-medium.onnx"
python scripts/render.py examples "$MODEL" ../shadow-demo
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames -of compact ../shadow-demo/reel.mp4
```

Choose a new output directory on every run to protect previous results.
The demo is intentionally short so that you can check speech, Persian shaping, animation and encoding before producing a full reel.

## Production workflow

1. Copy examples into a fresh project directory and choose a topic, audience, duration, mood, palette, font and motion style.
2. Write an opening question and a payoff, then map each intermediate claim to a visible change.
3. Apply the [integrated Ravan guide](references/ravan.md) and write an ordered JSON array in film.json.
4. Replace the sample drawing in art.js with artwork for the requested topic and aesthetic.
5. Run the same command with your project directory in place of examples.
6. Listen through voice.wav and use timeline.json to find the cues that need revision.
7. Render a new version after changing words, timing or geometry.
8. Check the finished MP4 on a phone and keep the source files with the export.

### Cue format

```json
[
  {
    "scene": "wind",
    "text": "سرعت باد چقدره؟",
    "spoken": "سرعتِ باد چقدره؟",
    "pause": 0.25
  }
]
```

| Field | Role |
| --- | --- |
| text | Required caption and default spoken line |
| spoken | Optional equivalent wording for Ganji pronunciation |
| pause | Seconds after speech, default 0.18 |
| scene | Project-specific drawing identifier |
| start and end | Seconds calculated by the renderer from actual audio samples |

### Drawing contract

The browser calls `draw(cue, progress, cover)` and expects a complete inline SVG string for a 1080 × 1920 viewport.
Progress starts at zero and approaches one within the cue.
Use `cue.start + progress * (cue.end - cue.start)` for a continuous clock across cuts.
The cover uses the first cue at midpoint with the cover flag enabled.
Return a dedicated composition for that flag when the first shot would crop poorly.
Use deterministic geometry so the same inputs reproduce the same picture.
Escape user text before adding it to SVG and run only project JavaScript you trust.
The renderer blocks browser network requests and expects self-contained drawings.
Keep captions inside the safe area and wrap long lines by measured width in your own layout.

### Output files

| Path | Contents |
| --- | --- |
| reel.mp4 | H.264 video at 30 fps with normalized AAC speech |
| voice.wav | Ganji performance with cue pauses |
| timeline.json | Measured cue boundaries in seconds |
| captions.srt | UTF-8 subtitles matching the visible text |
| cover.svg and cover.jpg | Editable and shareable portrait cover |
| scene-*.svg | Midpoint vector sample for each cue |

The renderer produces speech-only audio by default.
The skill handles editorial work such as fact checking, custom drawing, optional scoring, social copy and final review.
Keep film.json and art.js alongside the rendered samples to preserve animation logic.
Disclose synthetic narration when sharing the result.

## Troubleshooting

- For a missing Chromium executable, rerun the browser installation or set SVG_CHROME to a compatible local executable.
- For missing Persian glyphs, install the chosen font where Chromium can see it and restart the renderer.
- For a mismatched model, check that the dataset is ganji and the configuration filename ends in .onnx.json.
- For a duration mismatch, shorten or expand the script and rerender using the measured timeline.
- For an incorrect vowel, compare two speech inputs for the affected line while keeping the display text unchanged.
- For a silent or damaged export, inspect both streams with FFprobe and run the decode check below.

```sh
ffmpeg -v error -xerror -i ../shadow-demo/reel.mp4 -f null -
```
