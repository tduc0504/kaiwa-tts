"""Tạo MP3 hội thoại nhiều nhân vật từ scripts/*.txt theo characters.yml."""
import asyncio
import io
import re
import sys
import unicodedata
from pathlib import Path

import edge_tts
import yaml
from pydub import AudioSegment

ROOT = Path(__file__).parent
LINE_RE = re.compile(r"^([^\s:：]{1,20})[:：]\s*(.*)$")


def load_config():
    cfg = yaml.safe_load((ROOT / "characters.yml").read_text(encoding="utf-8"))
    return cfg["characters"], cfg.get("settings", {})


def parse_script(path, characters):
    # NFKC: sửa ký tự bộ thủ khi copy từ PDF (⽇ ⽬ ⾒ ⾷ → 日 目 見 食)
    text = unicodedata.normalize("NFKC", path.read_text(encoding="utf-8"))
    turns = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = LINE_RE.match(line)
        if m and (m.group(1) in characters or not turns):
            name, said = m.groups()
            if name not in characters:
                raise SystemExit(f"{path.name}: nhân vật '{name}' chưa có trong characters.yml")
            turns.append([name, said])
        elif turns:
            turns[-1][1] += line  # dòng bị ngắt giữa câu → nối vào dòng trước
        else:
            raise SystemExit(f"{path.name}: dòng đầu phải có dạng 'Tên：câu thoại'")
    return turns


async def synth(text, char):
    comm = edge_tts.Communicate(
        text,
        char["voice"],
        rate=char.get("rate", "+0%"),
        pitch=char.get("pitch", "+0Hz"),
    )
    buf = io.BytesIO()
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            buf.write(chunk["data"])
    buf.seek(0)
    return AudioSegment.from_file(buf, format="mp3")


async def build(path, characters, settings):
    turns = parse_script(path, characters)
    pause = AudioSegment.silent(settings.get("pause_ms", 500))
    audio = AudioSegment.silent(300)
    for name, said in turns:
        audio += await synth(said, characters[name]) + pause
    out = ROOT / "output" / f"{path.stem}.mp3"
    out.parent.mkdir(exist_ok=True)
    audio.export(out, format="mp3")
    print(f"OK  {path.name} -> {out.relative_to(ROOT)} ({len(audio) / 1000:.1f}s)")


async def main():
    characters, settings = load_config()
    files = [Path(a) for a in sys.argv[1:]] or sorted((ROOT / "scripts").glob("*.txt"))
    if not files:
        raise SystemExit("Không có file nào trong scripts/")
    for f in files:
        await build(f, characters, settings)


asyncio.run(main())
