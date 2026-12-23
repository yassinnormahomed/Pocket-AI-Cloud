import hashlib
import io
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from pocket_ai_cloud.diagnostics import RuntimeDiagnostics
from pocket_ai_cloud.diagnostics.gpu import GPU_NOT_AVAILABLE, GpuInfo
from pocket_ai_cloud.diagnostics.memory import DiskInfo, MemoryInfo
from pocket_ai_cloud.models import (
    LIKELY_FITS,
    NOT_RECOMMENDED,
    UNCERTAIN,
    ConfirmationRequired,
    DownloadError,
    ModelFile,
    ModelRepoInfo,
    download_gguf,
    preflight,
)

GIB = 1024**3


def diag(ram_gib=12, disk_gib=50, vram_gib=None):
    return RuntimeDiagnostics(
        is_colab=True, os_name="Linux", python_version="3.12", architecture="x86_64",
        cpu_model="CPU", logical_cpus=2,
        memory=MemoryInfo(total_bytes=16 * GIB,
                          available_bytes=None if ram_gib is None else int(ram_gib * GIB)),
        disk=DiskInfo(path=".", total_bytes=100 * GIB,
                      free_bytes=None if disk_gib is None else int(disk_gib * GIB)),
        gpu=GpuInfo(status=GPU_NOT_AVAILABLE,
                    free_vram_bytes=None if vram_gib is None else int(vram_gib * GIB)),
    )


INFO = ModelRepoInfo(repo_id="autor/modelo-GGUF", author="autor", gguf_files=())
DATA = b"GGUF" + b"x" * 996
FILE = ModelFile(filename="modelo-q4_k_m.gguf", size_bytes=len(DATA),
                 sha256=hashlib.sha256(DATA).hexdigest())


class FakeResponse(io.BytesIO):
    def __init__(self, data, status=200):
        super().__init__(data)
        self.status = status
        self.headers = {}


class TestPreflight(unittest.TestCase):
    def test_likely_fits_small_model(self):
        r = preflight(ModelFile("m-q4.gguf", size_bytes=1 * GIB), diag())
        self.assertEqual(r.status, LIKELY_FITS)

    def test_not_recommended_huge_model(self):
        r = preflight(ModelFile("m-q4.gguf", size_bytes=30 * GIB), diag())
        self.assertEqual(r.status, NOT_RECOMMENDED)

    def test_not_recommended_no_disk(self):
        r = preflight(ModelFile("m-q4.gguf", size_bytes=5 * GIB), diag(disk_gib=2))
        self.assertEqual(r.status, NOT_RECOMMENDED)

    def test_uncertain_unknown_size(self):
        r = preflight(ModelFile("m-q4.gguf", size_bytes=None), diag())
        self.assertEqual(r.status, UNCERTAIN)

    def test_uncertain_unknown_ram(self):
        r = preflight(ModelFile("m-q4.gguf", size_bytes=1 * GIB), diag(ram_gib=None))
        self.assertEqual(r.status, UNCERTAIN)

    def test_uncertain_near_limit(self):
        r = preflight(ModelFile("m-q4.gguf", size_bytes=10 * GIB), diag(ram_gib=12))
        self.assertEqual(r.status, UNCERTAIN)

    def test_uncertain_vram_offload(self):
        r = preflight(ModelFile("m-q4.gguf", size_bytes=10 * GIB),
                      diag(ram_gib=4, vram_gib=15))
        self.assertEqual(r.status, UNCERTAIN)


class TestDownload(unittest.TestCase):
    def test_requires_confirmation(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ConfirmationRequired):
                download_gguf(INFO, FILE, tmp)

    def test_download_complete_and_verified(self):
        seen = []
        with tempfile.TemporaryDirectory() as tmp:
            path = download_gguf(INFO, FILE, tmp, confirm=True,
                                 opener=lambda req: FakeResponse(DATA),
                                 progress=lambda d, t: seen.append((d, t)))
            self.assertEqual(path.read_bytes(), DATA)
            self.assertFalse(Path(str(path) + ".part").exists())
            self.assertEqual(seen[-1], (len(DATA), len(DATA)))

    def test_resume_with_range(self):
        with tempfile.TemporaryDirectory() as tmp:
            part = Path(tmp) / "modelo-q4_k_m.gguf.part"
            part.write_bytes(DATA[:400])
            captured = {}
            def opener(req):
                captured["range"] = req.headers.get("Range")
                return FakeResponse(DATA[400:], status=206)
            path = download_gguf(INFO, FILE, tmp, confirm=True, opener=opener)
            self.assertEqual(captured["range"], "bytes=400-")
            self.assertEqual(path.read_bytes(), DATA)

    def test_interrupted_keeps_part(self):
        class Boom(FakeResponse):
            def read(self, n=-1):
                raise ConnectionResetError("caiu")
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(DownloadError):
                download_gguf(INFO, FILE, tmp, confirm=True,
                              opener=lambda req: Boom(b""))
            self.assertTrue((Path(tmp) / "modelo-q4_k_m.gguf.part").exists())

    def test_size_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(DownloadError):
                download_gguf(INFO, FILE, tmp, confirm=True,
                              opener=lambda req: FakeResponse(DATA[:10]))

    def test_sha_mismatch_discards(self):
        bad = ModelFile(filename=FILE.filename, size_bytes=len(DATA), sha256="0" * 64)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(DownloadError):
                download_gguf(INFO, bad, tmp, confirm=True,
                              opener=lambda req: FakeResponse(DATA))
            self.assertFalse((Path(tmp) / "modelo-q4_k_m.gguf").exists())
            self.assertFalse((Path(tmp) / "modelo-q4_k_m.gguf.part").exists())

    def test_http_error(self):
        def opener(req):
            raise urllib.error.HTTPError(req.full_url, 404, "not found", None, None)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(DownloadError):
                download_gguf(INFO, FILE, tmp, confirm=True, opener=opener)

    def test_rejects_traversal(self):
        evil = ModelFile(filename="../evil.gguf", size_bytes=1)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(DownloadError):
                download_gguf(INFO, evil, tmp, confirm=True,
                              opener=lambda req: FakeResponse(b"x"))


if __name__ == "__main__":
    unittest.main()
