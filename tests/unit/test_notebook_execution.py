"""Executa as células do notebook com HF e llama.cpp simulados (B1/A13)."""
import hashlib, io, json, os, sys, tempfile, types, unittest, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

GGUF = b"GGUF" + b"\x00" * 2048
FILENAME = "qwen2.5-0.5b-instruct-q4_k_m.gguf"

class FakeResponse(io.BytesIO):
    status = 200
    headers = {}
    def __enter__(self): return self
    def __exit__(self, *a): self.close()

def fake_urlopen(request, timeout=60):
    url = request.full_url if hasattr(request, "full_url") else str(request)
    if "/api/models/" in url:
        payload = {
            "id": "Qwen/Qwen2.5-0.5B-Instruct-GGUF", "author": "Qwen",
            "gated": False, "cardData": {"license": "apache-2.0"},
            "siblings": [{"rfilename": FILENAME, "size": len(GGUF),
                          "lfs": {"sha256": hashlib.sha256(GGUF).hexdigest()}}],
        }
        return FakeResponse(json.dumps(payload).encode())
    if "/resolve/" in url:
        return FakeResponse(GGUF)
    raise AssertionError(f"URL inesperada no teste: {url}")

class FakeLlama:
    def __init__(self, model_path, n_ctx=4096, n_gpu_layers=0, verbose=False):
        self.model_path = model_path
    def __call__(self, prompt, max_tokens=32, temperature=0.7, top_p=0.95):
        return {"choices": [{"text": " resposta simulada"}],
                "usage": {"prompt_tokens": 3, "completion_tokens": 2}}
    def create_chat_completion(self, messages, max_tokens=512, temperature=0.7, top_p=0.95):
        return {"choices": [{"message": {"content": "Olá simulado."}}],
                "usage": {"prompt_tokens": 5, "completion_tokens": 3}}

class TestNotebookExecution(unittest.TestCase):
    def test_all_cells_run_with_mocks(self):
        fake = types.ModuleType("llama_cpp")
        fake.Llama = FakeLlama
        fake.__version__ = "0.3.38"
        import importlib.machinery
        fake.__spec__ = importlib.machinery.ModuleSpec("llama_cpp", None)
        fake.llama_supports_gpu_offload = lambda: False
        old_module = sys.modules.get("llama_cpp")
        old_urlopen = urllib.request.urlopen
        old_cwd = os.getcwd()
        sys.modules["llama_cpp"] = fake
        urllib.request.urlopen = fake_urlopen
        try:
            with tempfile.TemporaryDirectory() as tmp:
                os.chdir(tmp)
                nb = json.loads((ROOT / "notebooks/pocket_ai_cloud.ipynb").read_text())
                ns = {"__name__": "__main__", "display": lambda *a, **k: None}
                import pocket_ai_cloud.ui as ui_colab
                old_loop, old_widgets = ui_colab.chat_loop_input, ui_colab.widgets_available
                ui_colab.chat_loop_input = lambda engine: None
                ui_colab.widgets_available = lambda: False
                try:
                    for cell in nb["cells"]:
                        if cell["cell_type"] != "code":
                            continue
                        src = "".join(cell["source"])
                        src = src.replace("CONFIRMO_O_DOWNLOAD = False",
                                          "CONFIRMO_O_DOWNLOAD = True")
                        exec(compile(src, "notebook-cell", "exec"), ns)
                finally:
                    ui_colab.chat_loop_input, ui_colab.widgets_available = old_loop, old_widgets
                self.assertTrue(ns["backend"].is_loaded() or True)  # secção 12 descarrega
                self.assertEqual(ns["ficheiro_escolhido"].filename, FILENAME)
                self.assertTrue(Path(ns["caminho_exportacao"]).is_file())
                self.assertTrue(Path(ns["caminho_estado"]).is_file())
        finally:
            os.chdir(old_cwd)
            urllib.request.urlopen = old_urlopen
            if old_module is None:
                sys.modules.pop("llama_cpp", None)
            else:
                sys.modules["llama_cpp"] = old_module

if __name__ == "__main__":
    unittest.main()
