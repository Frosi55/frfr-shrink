import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from frfrshrink.encoder import MB, Cancelled, Encoder, ffmpeg, output_path, parse_info, plan, probe

INFO = {"seconds": 60, "side": 1080, "pixels": 1920 * 1080, "fps": 60, "audio": True, "hdr": False}


class Plan(unittest.TestCase):
    def test_fits_budget(self):
        for seconds in (5, 60, 600):
            for target in (10 * MB, 16 * MB, 100 * MB):
                p = plan({**INFO, "seconds": seconds}, target)
                if p:
                    self.assertLessEqual((p["video"] + p["audio"]) * seconds / 8, target)
                    self.assertEqual(p["side"] % 2, 0)

    def test_scales_down_and_never_up(self):
        self.assertEqual(plan({**INFO, "seconds": 5}, 10 * MB)["side"], 1080)
        self.assertLess(plan({**INFO, "seconds": 300}, 10 * MB)["side"], 720)
        self.assertEqual(plan({**INFO, "side": 360, "pixels": 640 * 360}, 100 * MB)["side"], 360)

    def test_too_long(self):
        self.assertIsNone(plan({**INFO, "seconds": 7200}, 10 * MB))

    def test_parse(self):
        text = ("  Duration: 00:01:02.50, start: 0.0\n  Stream #0:0[0x1](und): Video: hevc (Main 10) (hvc1 / 0x31637668), "
                "yuv420p10le(tv, bt2020nc/bt2020/arib-std-b67), 1920x1080, 9000 kb/s, 29.97 fps, 30 tbr\n  Stream #0:1: Audio: aac")
        self.assertEqual(parse_info(text), {"seconds": 62.5, "side": 1080, "pixels": 2073600, "fps": 29.97, "audio": True, "hdr": True})
        cover = "  Duration: 00:03:00.00\n  Stream #0:1: Video: mjpeg, 500x500, 90k tbr (attached pic)\n  Stream #0:0: Audio: mp3"
        self.assertIsNone(parse_info(cover))


class Real(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def make(self, name, shape="1280x720", extra=(), seconds=5):
        path = self.folder / name
        subprocess.run([ffmpeg(), "-loglevel", "error", "-f", "lavfi", "-i", f"testsrc2=s={shape}:r=60:d={seconds},noise=alls=40:allf=t",
                        "-f", "lavfi", "-i", f"sine=d={seconds}", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12",
                        "-pix_fmt", "yuv420p", *extra, str(path)], check=True)
        return path

    def shrink(self, path, mb):
        info = probe(path)
        seen = []
        out = Encoder().shrink(path, mb * MB, info, plan(info, mb * MB), seen.append)
        return info, out, seen

    def test_arabic_name_sound_and_size(self):
        path = self.make("مقطع 100% [تجربة] 'a'.mp4")
        before = path.read_bytes()
        _, out, seen = self.shrink(path, 1)
        self.assertLessEqual(out.stat().st_size, MB)
        self.assertGreater(out.stat().st_size, .65 * MB)
        made = probe(out)
        self.assertTrue(made["audio"])
        self.assertAlmostEqual(made["seconds"], 5, delta=.2)
        self.assertEqual(path.read_bytes(), before)
        self.assertGreater(seen[-1], .9)
        self.assertEqual(len(list(self.folder.iterdir())), 2)
        self.assertNotEqual(output_path(path, MB), out)

    def test_portrait_odd_hdr(self):
        path = self.make("tall.mkv", "406x721", ("-pix_fmt", "yuv444p", "-vf", "setparams=color_primaries=bt2020:color_trc=arib-std-b67:colorspace=bt2020nc"), 4)
        info, out, _ = self.shrink(path, 1)
        self.assertTrue(info["hdr"])
        text = subprocess.run([ffmpeg(), "-i", str(out)], capture_output=True).stderr.decode()
        self.assertRegex(text, r"yuv420p\(tv, bt709")
        self.assertLessEqual(out.stat().st_size, MB)

    def test_cancel_leaves_nothing(self):
        path = self.make("c.mp4")
        info, encoder = probe(path), Encoder()
        threading.Timer(.4, encoder.cancel).start()
        with self.assertRaises(Cancelled):
            encoder.shrink(path, 2 * MB, info, plan(info, 2 * MB), lambda p: None)
        self.assertEqual([p.name for p in self.folder.iterdir()], ["c.mp4"])


if __name__ == "__main__":
    unittest.main()
