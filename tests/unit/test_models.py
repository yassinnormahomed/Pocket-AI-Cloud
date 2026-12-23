import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from pocket_ai_cloud.models import (
    CatalogNetworkError,
    InvalidRepoId,
    InvalidSelection,
    NoGGUFFiles,
    RepoAccessError,
    RepoNotFound,
    fetch_model_info,
    format_model_info,
    infer_quantization,
    select_gguf_file,
    validate_repo_id,
)

PAYLOAD = {
    "id": "autor/modelo-GGUF",
    "author": "autor",
    "gated": False,
    "lastModified": "2026-01-01T00:00:00.000Z",
    "cardData": {"license": "apache-2.0"},
    "tags": ["license:apache-2.0"],
    "siblings": [
        {"rfilename": "README.md", "size": 100},
        {"rfilename": "modelo-q8_0.gguf", "size": 800, "lfs": {"sha256": "abc", "size": 800}},
        {"rfilename": "modelo-q4_k_m.gguf", "size": 400, "lfs": {"sha256": "def", "size": 400}},
        {"rfilename": "modelo-fp16.gguf", "size": 1600},
    ],
}


def fetch_ok(url):
    assert url.startswith("https://huggingface.co/api/models/")
    return 200, PAYLOAD


class TestRepoId(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate_repo_id(" Qwen/Qwen2.5-0.5B-Instruct-GGUF "),
                         "Qwen/Qwen2.5-0.5B-Instruct-GGUF")

    def test_malformed(self):
        for bad in ("", "sem-barra", "a/b/c", "../etc", "autor/", "/nome", "a b/c"):
            with self.assertRaises(InvalidRepoId):
                validate_repo_id(bad)


class TestFetch(unittest.TestCase):
    def test_multiple_gguf_sorted_with_metadata(self):
        info = fetch_model_info("autor/modelo-GGUF", fetch=fetch_ok)
        self.assertEqual(info.license, "apache-2.0")
        self.assertEqual(
            [f.filename for f in info.gguf_files],
            ["modelo-q4_k_m.gguf", "modelo-q8_0.gguf", "modelo-fp16.gguf"],
        )
        self.assertEqual(info.gguf_files[0].quantization, "Q4_K_M")
        self.assertEqual(info.gguf_files[0].sha256, "def")
        self.assertIn("Nenhum download foi iniciado", format_model_info(info))

    def test_not_found(self):
        with self.assertRaises(RepoNotFound):
            fetch_model_info("autor/inexistente", fetch=lambda url: (404, None))

    def test_private_or_gated_access(self):
        for status in (401, 403):
            with self.assertRaises(RepoAccessError):
                fetch_model_info("autor/privado", fetch=lambda url, s=status: (s, None))

    def test_rate_limit_and_server_error(self):
        for status in (429, 500):
            with self.assertRaises(CatalogNetworkError):
                fetch_model_info("autor/modelo", fetch=lambda url, s=status: (s, None))

    def test_no_gguf(self):
        payload = dict(PAYLOAD, siblings=[{"rfilename": "model.safetensors", "size": 10}])
        with self.assertRaises(NoGGUFFiles):
            fetch_model_info("autor/modelo", fetch=lambda url: (200, payload))

    def test_missing_license_is_unknown_not_invented(self):
        payload = dict(PAYLOAD, cardData={}, tags=[])
        info = fetch_model_info("autor/modelo-GGUF", fetch=lambda url: (200, payload))
        self.assertIsNone(info.license)
        self.assertIn("não identificada", format_model_info(info))

    def test_gated_warning(self):
        payload = dict(PAYLOAD, gated="manual")
        info = fetch_model_info("autor/modelo-GGUF", fetch=lambda url: (200, payload))
        self.assertTrue(info.gated)
        self.assertTrue(any("gated" in w for w in info.warnings))

    def test_large_file_size_kept(self):
        payload = dict(PAYLOAD, siblings=[
            {"rfilename": "grande-q4_k_m.gguf", "size": 20 * 1024**3}])
        info = fetch_model_info("autor/grande", fetch=lambda url: (200, payload))
        self.assertEqual(info.gguf_files[0].size_bytes, 20 * 1024**3)


class TestSelection(unittest.TestCase):
    def setUp(self):
        self.info = fetch_model_info("autor/modelo-GGUF", fetch=fetch_ok)

    def test_explicit_selection(self):
        chosen = select_gguf_file(self.info, "modelo-q4_k_m.gguf")
        self.assertEqual(chosen.size_bytes, 400)

    def test_rejects_non_gguf_and_unknown(self):
        with self.assertRaises(InvalidSelection):
            select_gguf_file(self.info, "README.md")
        with self.assertRaises(InvalidSelection):
            select_gguf_file(self.info, "outro-q4_k_m.gguf")


class TestQuantization(unittest.TestCase):
    def test_inference(self):
        self.assertEqual(infer_quantization("qwen2.5-0.5b-instruct-q4_k_m.gguf"), "Q4_K_M")
        self.assertEqual(infer_quantization("modelo-IQ2_XS.gguf"), "IQ2_XS")
        self.assertIsNone(infer_quantization("modelo.gguf"))


if __name__ == "__main__":
    unittest.main()
