import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from pocket_ai_cloud.backends import (
    STATE_EMPTY,
    STATE_FAILED,
    STATE_READY,
    GenerationError,
    LlamaCppBackend,
    ModelLoadError,
    install_command,
)
from pocket_ai_cloud.config import PocketAIConfig

CFG = PocketAIConfig(context_size=512, max_output_tokens=32)


class FakeLlama:
    def __init__(self, model_path, n_ctx, n_gpu_layers=0, verbose=False):
        self.model_path = model_path
        self.n_ctx = n_ctx

    def __call__(self, prompt, max_tokens, temperature, top_p):
        return {"choices": [{"text": " resposta"}],
                "usage": {"prompt_tokens": 3, "completion_tokens": 2}}

    def create_chat_completion(self, messages, max_tokens, temperature, top_p):
        return {"choices": [{"message": {"content": "olá"}}],
                "usage": {"prompt_tokens": 5, "completion_tokens": 1}}


def gguf_file(tmp, name="modelo.gguf", magic=b"GGUF"):
    path = Path(tmp) / name
    path.write_bytes(magic + b"\0" * 100)
    return path


class TestBackend(unittest.TestCase):
    def test_load_generate_unload(self):
        with tempfile.TemporaryDirectory() as tmp:
            backend = LlamaCppBackend(llama_factory=FakeLlama)
            self.assertFalse(backend.is_loaded())
            info = backend.load_model(gguf_file(tmp), CFG)
            self.assertEqual(info.state, STATE_READY)
            self.assertEqual(info.device, "cpu")
            result = backend.generate_text("Era uma vez", CFG)
            self.assertEqual(result.text, " resposta")
            self.assertEqual(result.completion_tokens, 2)
            chat = backend.generate_chat([{"role": "user", "content": "oi"}], CFG)
            self.assertEqual(chat.text, "olá")
            backend.unload_model()
            self.assertFalse(backend.is_loaded())
            self.assertEqual(backend.get_runtime_info().state, STATE_EMPTY)

    def test_generate_without_model(self):
        backend = LlamaCppBackend(llama_factory=FakeLlama)
        with self.assertRaises(GenerationError):
            backend.generate_text("oi", CFG)

    def test_missing_file_and_invalid_gguf(self):
        backend = LlamaCppBackend(llama_factory=FakeLlama)
        with self.assertRaises(ModelLoadError):
            backend.load_model("/nao/existe.gguf", CFG)
        self.assertEqual(backend.get_runtime_info().state, STATE_FAILED)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ModelLoadError):
                backend.load_model(gguf_file(tmp, magic=b"XXXX"), CFG)

    def test_load_failure_is_actionable(self):
        def boom(**kwargs):
            raise MemoryError("oom")
        with tempfile.TemporaryDirectory() as tmp:
            backend = LlamaCppBackend(llama_factory=boom)
            with self.assertRaises(ModelLoadError):
                backend.load_model(gguf_file(tmp), CFG)
            self.assertFalse(backend.is_loaded())

    def test_reload_replaces_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            backend = LlamaCppBackend(llama_factory=FakeLlama)
            backend.load_model(gguf_file(tmp, "a.gguf"), CFG)
            backend.load_model(gguf_file(tmp, "b.gguf"), CFG)
            self.assertTrue(backend.get_runtime_info().model_path.endswith("b.gguf"))

    def test_install_command_pinned_no_shell(self):
        cmd = install_command()
        self.assertIn("llama-cpp-python==0.3.38", cmd)
        self.assertTrue(any("whl/cpu" in part for part in cmd))
        self.assertTrue(any("whl/cu124" in part for part in install_command(gpu=True)))


if __name__ == "__main__":
    unittest.main()
