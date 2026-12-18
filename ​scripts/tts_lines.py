import argparse, asyncio, hashlib, json, zipfile
from pathlib import Path
import edge_tts

async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input-json", required=True)
    ap.add_argument("--default-voice", default="en-US-GuyNeural")
    ap.add_argument("--out-zip", default="tts_bundle.zip")
    args = ap.parse_args()

    lines = json.loads(Path(args.input_json).read_text(encoding="utf-8"))
    tmp = Path("tts_tmp")
    tmp.mkdir(parents=True, exist_ok=True)
    entries = []

    for idx, item in enumerate(lines, start=1):
        fname = f"{idx:03d}.mp3"
        out_file = tmp / fname
        voice = item.get("voice") or args.default_voice
        text = item["line"]
        await edge_tts.Communicate(text, voice).save(str(out_file))
        sha = hashlib.sha256(out_file.read_bytes()).hexdigest()
        entries.append({"id": idx, "speaker": item.get("speaker", ""), "voice": voice, "file": fname, "sha256": sha})

    manifest_path = tmp / "tts_manifest.json"
    manifest_path.write_text(json.dumps({"lines": entries}, indent=2), encoding="utf-8")

    out_path = Path(args.out_zip)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(tmp.iterdir()):
            zf.write(p, arcname=p.name)

    print("ZIP_SHA256:", hashlib.sha256(out_path.read_bytes()).hexdigest())

if __name__ == "__main__":
    asyncio.run(main())
