import os
import re
import shutil
import subprocess
import tempfile
import threading
import zipfile
from pathlib import Path

from .base import data_dir, resource
from .shell import NO_WINDOW

MB = 1000 * 1000
AUDIO = 128_000
SIDES = [2160, 1440, 1080, 720, 540, 480, 360, 240]
MIN_VIDEO = 60_000
SAFETY = .97
TONEMAP = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")


class Cancelled(Exception):
    pass


_unpack = threading.Lock()


def ffmpeg():
    """FFmpeg is big, so the program carries it zipped and unpacks it once, not on every start."""
    plain = resource("vendor", "ffmpeg.exe")
    if plain.exists():
        return str(plain)
    with _unpack, zipfile.ZipFile(resource("ffmpeg.zip")) as archive:
        entry = archive.getinfo("ffmpeg.exe")
        folder = data_dir("FrFr Shrink") / "bin"
        folder.mkdir(exist_ok=True)
        path = folder / f"ffmpeg-{entry.CRC:08x}.exe"
        if not path.exists() or path.stat().st_size != entry.file_size:
            temp = path.with_suffix(".tmp")
            with archive.open(entry) as source, open(temp, "wb") as target:
                shutil.copyfileobj(source, target, 1 << 20)
            temp.replace(path)
            for old in folder.glob("ffmpeg-*.exe"):
                if old != path:
                    old.unlink(missing_ok=True)
        return str(path)


def parse_info(text):
    """Reads what `ffmpeg -i` prints. None when there is no video or no length."""
    length = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", text)
    video = next((line for line in text.splitlines() if re.search(r"Stream #.*: Video:", line) and "attached pic" not in line), None)
    shape = re.search(r"[ ,](\d{2,5})x(\d{2,5})", video or "")
    if not length or not shape:
        return None
    seconds = int(length[1]) * 3600 + int(length[2]) * 60 + float(length[3])
    if seconds <= 0:
        return None
    rate = re.search(r"([\d.]+) fps", video) or re.search(r"([\d.]+) tbr", video)
    return {
        "seconds": seconds,
        "side": min(int(shape[1]), int(shape[2])),
        "pixels": int(shape[1]) * int(shape[2]),
        "fps": float(rate[1]) if rate else 30.0,
        "audio": bool(re.search(r"Stream #.*: Audio:", text)),
        "hdr": "smpte2084" in video or "arib-std-b67" in video,
    }


def probe(path):
    done = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(path)], capture_output=True, stdin=subprocess.DEVNULL,
                          creationflags=NO_WINDOW, timeout=60)
    return parse_info(done.stderr.decode("utf-8", "replace"))


def plan(info, target):
    """Picks bitrate, resolution and frame rate for a file of `target` bytes. None when the video is too long for it."""
    total = target * 8 * SAFETY / info["seconds"]
    audio = 0
    if info["audio"]:
        audio = next((a for a in (AUDIO, 96_000, 64_000, 48_000) if a <= total * .15), 32_000)
    video = total - audio
    if video < MIN_VIDEO:
        return None
    fps = min(info["fps"], 60)
    shape = info["pixels"] / info["side"] ** 2

    def quality(side, rate):
        return video / (side * side * shape * rate)

    if fps > 31 and quality(min(info["side"], 720), fps) < .05:
        fps = 30
    options = [info["side"]] + [s for s in SIDES if s < info["side"]]
    side = next((s for s in options if quality(s, fps) >= .045), options[-1])
    return {"video": int(video), "audio": audio, "side": side // 2 * 2, "fps": fps}


def output_path(source, target):
    source = Path(source)
    base = f"{source.stem} ({target // MB}MB)"
    for n in range(1, 1000):
        path = source.with_name(f"{base}.mp4" if n == 1 else f"{base} {n}.mp4")
        if not path.exists():
            return path
    raise FileExistsError(base)


class Encoder:
    def __init__(self):
        self._process = None
        self._cancelled = threading.Event()

    def cancel(self):
        self._cancelled.set()
        process = self._process
        if process:
            try:
                process.kill()
            except OSError:
                pass

    def _run(self, args, seconds, progress):
        if self._cancelled.is_set():
            raise Cancelled
        self._process = subprocess.Popen(
            [ffmpeg(), "-hide_banner", "-loglevel", "error", "-nostats", "-progress", "pipe:1", "-y", *args],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
            creationflags=NO_WINDOW | 0x4000, text=True, encoding="utf-8", errors="replace")
        with self._process as process:
            for line in process.stdout:
                key, _, value = line.strip().partition("=")
                if key == "out_time_us" and value.lstrip("-").isdigit():
                    progress(min(max(int(value) / 1e6 / seconds, 0), 1))
        code = process.returncode
        if self._cancelled.is_set():
            raise Cancelled
        if code != 0:
            raise RuntimeError("ffmpeg")

    def shrink(self, source, target, info, choice, progress):
        final = output_path(source, target)
        partial = final.with_name(final.stem + ".part.mp4")
        side, video = choice["side"], choice["video"]
        scale = f"scale='if(gt(iw,ih),-2,{side})':'if(gt(iw,ih),{side},-2)':flags=lanczos"
        filters = (TONEMAP if info["hdr"] else "") + scale
        if choice["fps"] < info["fps"] - .5:
            filters += f",fps={choice['fps']:g}"
        try:
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
                log = os.path.join(folder, "pass")
                for attempt in range(3):
                    shared = ["-i", str(source), "-map", "0:v:0", "-vf", filters, "-c:v", "libx264", "-preset", "medium",
                              "-pix_fmt", "yuv420p", "-b:v", str(video), "-passlogfile", log]
                    self._run([*shared, "-pass", "1", "-an", "-f", "null", "NUL"], info["seconds"], lambda p: progress(p * .4))
                    sound = ["-map", "0:a:0", "-c:a", "aac", "-b:a", str(choice["audio"]), "-ac", "2"] if choice["audio"] else ["-an"]
                    self._run([*shared, "-pass", "2", *sound, "-map_metadata", "-1", "-movflags", "+faststart", str(partial)],
                              info["seconds"], lambda p: progress(.4 + p * .6))
                    made = partial.stat().st_size
                    if made <= target:
                        os.rename(partial, final)
                        return final
                    video = int(video * target / made * .96)
                raise RuntimeError("size")
        finally:
            partial.unlink(missing_ok=True)
