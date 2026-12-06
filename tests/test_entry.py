"""实跑根目录入口，检查无网络、确定性、成品与临时文件清理。"""

import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import unittest
import zlib


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = Path("/output")
GUARD = """
import runpy, sys
def deny_network(event, args):
    if event.startswith('socket.') and event not in ('socket.__new__',):
        raise RuntimeError('测试禁止网络：' + event)
sys.addaudithook(deny_network)
runpy.run_path('main.py', run_name='__main__')
"""


class EntryTest(unittest.TestCase):
    def test_offline_png_twice(self):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
        if sys.platform == "linux":
            env["MAKEFUN_VENDOR"] = "1"
        OUTPUT.mkdir(parents=True, exist_ok=True)
        before = {p.name for p in OUTPUT.iterdir() if p.name != "entry.png"}
        hashes = []
        for number in range(2):
            result = subprocess.run(
                [sys.executable, "-X", "utf8", "-c", GUARD], cwd=ROOT,
                env=env, capture_output=True, text=True, encoding="utf-8",
                check=True, timeout=60,
            )
            metadata = json.loads(result.stdout)
            raw = (OUTPUT / "entry.png").read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            self.assertEqual(metadata["sha256"], digest)
            self.assertEqual(metadata["stories"], 38)
            self.assertLessEqual(len(raw), 1048576)
            self.assertEqual(raw[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(struct.unpack(">II", raw[16:24]), (1024, 1024))
            offset = 8
            while offset < len(raw):
                size = struct.unpack(">I", raw[offset:offset + 4])[0]
                chunk = raw[offset + 4:offset + 8 + size]
                expected = struct.unpack(">I", raw[offset + 8 + size:offset + 12 + size])[0]
                self.assertEqual(zlib.crc32(chunk) & 0xFFFFFFFF, expected)
                offset += size + 12
            self.assertEqual(offset, len(raw))
            self.assertEqual(raw[-8:-4], b"IEND")
            hashes.append(digest)
            print(f"运行 {number + 1}: {digest} / {len(raw)} bytes", flush=True)
        self.assertEqual(hashes[0], hashes[1])
        after = {p.name for p in OUTPUT.iterdir() if p.name != "entry.png"}
        self.assertEqual(before, after)

    @unittest.skipUnless(sys.platform == "linux", "随附 wheel 为 Linux CPython 3.13")
    def test_vendor_cleanup_on_exception(self):
        guard = """
import main
before = set(main.OUTPUT.iterdir())
try:
    with main.pillow_runtime() as modules:
        modules[0].new('RGB', (8, 8))
        raise RuntimeError('有意测试异常清理')
except RuntimeError as error:
    assert str(error) == '有意测试异常清理'
assert set(main.OUTPUT.iterdir()) == before
"""
        subprocess.run(
            [sys.executable, "-X", "utf8", "-c", guard], cwd=ROOT,
            env=dict(os.environ, MAKEFUN_VENDOR="1", PYTHONDONTWRITEBYTECODE="1"),
            check=True, timeout=60,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
