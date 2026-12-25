"""Render a trusted local SVG project with Ganji narration."""
import argparse
import json
import math
import os
import subprocess
import wave
from pathlib import Path

from piper_tts import PiperVoice
from playwright.sync_api import sync_playwright


def stamp(seconds):
    minutes, ms = divmod(round(seconds * 1000), 60000)
    return f"{minutes//60:02}:{minutes%60:02}:{ms//1000:02},{ms%1000:03}"


def narrate(model, cues, out):
    config = json.loads(Path(str(model) + ".json").read_text())
    if config.get("dataset") != "ganji":
        raise ValueError("Expected the Ganji ONNX model and its matching configuration")
    voice = PiperVoice.load(str(model))
    rate = voice.config.sample_rate
    subtitles = []
    with wave.open(str(out / "voice.wav"), "wb") as track:
        track.setparams((1, 2, rate, 0, "NONE", "NONE"))
        for index, cue in enumerate(cues, 1):
            cue["start"] = track.tell() / rate
            for chunk in voice.synthesize(cue.get("spoken", cue["text"])):
                track.writeframes(chunk.audio_int16_bytes)
            if track.tell() / rate == cue["start"]:
                raise ValueError(f"Empty narration in cue {index}")
            track.writeframes(bytes(2 * round(rate * cue.get("pause", 0.18))))
            cue["end"] = track.tell() / rate
            span = stamp(cue["start"]) + " --> " + stamp(cue["end"])
            subtitles.append(f"{index}\n{span}\n{cue['text']}\n")
    (out / "captions.srt").write_text("\n".join(subtitles), encoding="utf8")
    (out / "timeline.json").write_text(json.dumps(cues, ensure_ascii=False, indent=2), encoding="utf8")


def render(project, out, cues):
    frames = math.ceil(cues[-1]["end"] * 30)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("SVG_CHROME"))
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        page.route("**/*", lambda route: route.abort())
        page.set_content('<body style="margin:0"></body>')
        page.add_script_tag(content=(project / "art.js").read_text(encoding="utf8"))

        def draw(i, progress, cover=False):
            svg = page.evaluate("args => draw(...args)", [cues[i], progress, cover])
            page.evaluate("svg => { document.body.innerHTML = svg; return document.fonts.ready.then(()=>true) }", svg)
            return svg

        cover = draw(0, 0.5, True)
        (out / "cover.svg").write_text(cover, encoding="utf8")
        page.screenshot(path=str(out / "cover.jpg"), quality=96)
        for i in range(len(cues)):
            (out / f"scene-{i+1:02}.svg").write_text(draw(i, 0.5), encoding="utf8")
        command = [
            "ffmpeg", "-v", "error", "-f", "image2pipe", "-framerate", "30",
            "-vcodec", "mjpeg", "-i", "-", "-i", str(out / "voice.wav"),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=8,aresample=48000,apad",
            "-t", str(frames / 30), "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "17", "-c:a", "aac", "-movflags", "+faststart", str(out / "reel.mp4")
        ]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
            i = 0
            for f in range(frames):
                t = f / 30
                while t >= cues[i]["end"]:
                    i += 1
                cue = cues[i]
                draw(i, (t - cue["start"]) / (cue["end"] - cue["start"]))
                encoder.stdin.write(page.screenshot(type="jpeg", quality=96))
        if encoder.returncode:
            raise RuntimeError("FFmpeg failed")
        browser.close()
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(out / "reel.mp4"), "-f", "null", "-"], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("project", type=Path)
    parser.add_argument("model", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    cues = json.loads((args.project / "film.json").read_text(encoding="utf8"))
    if not cues or any(not c["text"].strip() for c in cues):
        parser.error("Provide at least one caption and no empty cues")
    args.output.mkdir(parents=True, exist_ok=False)
    narrate(args.model, cues, args.output)
    render(args.project, args.output, cues)
