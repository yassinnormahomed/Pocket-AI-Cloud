import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import pocket_ai_cloud
from pocket_ai_cloud.config import DEFAULT_BRANCH, REPO_URL, PocketAIConfig


class TestPackage(unittest.TestCase):
    def test_version(self):
        self.assertEqual(pocket_ai_cloud.__version__, "0.1.0")

    def test_repo_constants(self):
        self.assertTrue(REPO_URL.startswith("https://github.com/"))
        self.assertEqual(DEFAULT_BRANCH, "main")


class TestConfig(unittest.TestCase):
    def test_defaults_are_valid(self):
        cfg = PocketAIConfig()
        self.assertEqual(cfg.context_size, 4096)
        self.assertLess(cfg.max_output_tokens, cfg.context_size)

    def test_rejects_out_of_range(self):
        for kwargs in (
            {"context_size": 128},
            {"temperature": 3.0},
            {"top_p": 0.0},
            {"max_output_tokens": 0},
            {"context_size": 512, "max_output_tokens": 512},
        ):
            with self.assertRaises(ValueError):
                PocketAIConfig(**kwargs)


if __name__ == "__main__":
    unittest.main()
