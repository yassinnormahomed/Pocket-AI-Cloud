import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from pocket_ai_cloud.backends.base import BackendInfo, GenerationResult
from pocket_ai_cloud.chat import ChatEngine
from pocket_ai_cloud.config import PocketAIConfig
from pocket_ai_cloud.diagnostics import RuntimeDiagnostics
from pocket_ai_cloud.diagnostics.gpu import GPU_NOT_AVAILABLE, GpuInfo
from pocket_ai_cloud.diagnostics.memory import DiskInfo, MemoryInfo
from pocket_ai_cloud.models import download_gguf, preflight
from pocket_ai_cloud.models.metadata import ModelFile, ModelRepoInfo


def diag(ram_gib=11.6):
    return RuntimeDiagnostics(
        is_colab=True, os_name="Linux", python_version="3.13", architecture="x86_64",
        cpu_model="Xeon", logical_cpus=2,
        memory=MemoryInfo(total_bytes=int(12.7*1024**3), available_bytes=int(ram_gib*1024**3)),
        disk=DiskInfo(path=".", total_bytes=100*1024**3, free_bytes=90*1024**3),
        gpu=GpuInfo(status=GPU_NOT_AVAILABLE))


class TestPreflightStrict(unittest.TestCase):
    def test_14gib_on_11gib_ram_not_recommended(self):  # A8
        f = ModelFile(filename="grande-q4_k_m.gguf", size_bytes=int(14*1024**3))
        self.assertEqual(preflight(f, diag()).status, "NOT_RECOMMENDED")


class TestDownloadPartComplete(unittest.TestCase):
    def _info_file(self, data):
        import hashlib
        f = ModelFile(filename="m-q4_k_m.gguf", size_bytes=len(data),
                      sha256=hashlib.sha256(data).hexdigest())
        return ModelRepoInfo(repo_id="autor/modelo", author="autor",
                             gguf_files=(f,), license="apache-2.0"), f

    def test_complete_part_finalizes_without_network(self):  # A7
        data = b"GGUF" + b"x" * 100
        info, f = self._info_file(data)
        with tempfile.TemporaryDirectory() as tmp:
            part = Path(tmp) / "m-q4_k_m.gguf.part"
            part.write_bytes(data)
            def opener(req):
                raise AssertionError("não devia ir à rede")
            out = download_gguf(info, f, tmp, confirm=True, opener=opener)
            self.assertEqual(out.read_bytes(), data)

    def test_416_discards_part_with_clear_error(self):  # A7
        data = b"GGUF" + b"x" * 100
        info, f = self._info_file(data)
        with tempfile.TemporaryDirectory() as tmp:
            part = Path(tmp) / "m-q4_k_m.gguf.part"
            part.write_bytes(data[:50])
            def opener(req):
                raise urllib.error.HTTPError(req.full_url, 416, "range", {}, None)
            with self.assertRaises(Exception) as ctx:
                download_gguf(info, f, tmp, confirm=True, opener=opener)
            self.assertIn("recomeçar do zero", str(ctx.exception))
            self.assertFalse(part.exists())


class FakeBackend:
    def is_loaded(self): return True
    def get_runtime_info(self):
        return BackendInfo(name="fake", available=True, version="0",
                           state="READY", model_path="m.gguf", device="cpu")
    def generate_chat(self, messages, config):
        self.last = messages
        return GenerationResult(text="ok", prompt_tokens=1,
                                completion_tokens=1, elapsed_seconds=0.1)


class TestContextTrim(unittest.TestCase):
    def test_long_conversation_trims_oldest(self):  # A6
        cfg = PocketAIConfig(context_size=512, max_output_tokens=64)
        engine = ChatEngine(FakeBackend(), cfg)
        for i in range(30):
            engine.send(f"pergunta numero {i} " + "palavra " * 40)
        self.assertGreater(engine.trimmed_messages, 0)
        sent = engine.backend.last
        self.assertLess(len(sent), 61)
        self.assertIn("pergunta numero 29", sent[-1]["content"])


if __name__ == "__main__":
    unittest.main()
