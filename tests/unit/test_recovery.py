import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from pocket_ai_cloud.chat import Conversation
from pocket_ai_cloud.config import PocketAIConfig
from pocket_ai_cloud.utils import (
    RecoveryError,
    capture_state,
    explain_error,
    load_state,
    recovery_instructions,
    save_state,
)


def make_state():
    conv = Conversation(system_prompt="Sê breve.")
    conv.add_user("Olá")
    conv.add_assistant("Olá!")
    return capture_state(
        model_repo="Qwen/Qwen2.5-0.5B-Instruct-GGUF",
        model_file="qwen2.5-0.5b-instruct-q4_k_m.gguf",
        config=PocketAIConfig(context_size=2048),
        conversation=conv,
    )


class TestState(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = save_state(make_state(), Path(tmp) / "estado.json")
            restored = load_state(path)
            self.assertEqual(restored.model_repo, "Qwen/Qwen2.5-0.5B-Instruct-GGUF")
            self.assertEqual(restored.config.context_size, 2048)
            self.assertEqual(len(restored.conversation), 2)
            self.assertEqual(restored.conversation.system_prompt, "Sê breve.")

    def test_missing_corrupt_and_wrong_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(RecoveryError):
                load_state(Path(tmp) / "nada.json")
            bad = Path(tmp) / "mau.json"
            bad.write_text("{isto não é json", encoding="utf-8")
            with self.assertRaises(RecoveryError):
                load_state(bad)
            old = Path(tmp) / "velho.json"
            old.write_text(json.dumps({"version": 99}), encoding="utf-8")
            with self.assertRaises(RecoveryError):
                load_state(old)

    def test_state_has_no_secret_keys(self):
        text = json.dumps(make_state().to_dict()).lower()
        for word in ('"hf_token"', '"password"', '"secret"', '"api_key"'):
            self.assertNotIn(word, text)


class TestExplain(unittest.TestCase):
    def test_known_failures_get_next_step(self):
        for message, expected in [
            ("CUDA out of memory", "quantização menor"),
            ("HTTP 404", "autor/nome"),
            ("HTTP 403 gated", "públicos"),
            ("HTTP 429", "Espera"),
            ("SHA-256 não confere", "descartado"),
            ("connection timeout", "retomam"),
            ("algo estranho", "Repete a célula"),
        ]:
            explained = explain_error(RuntimeError(message))
            self.assertIn("O que aconteceu:", explained)
            self.assertIn(expected, explained)

    def test_recovery_instructions_cover_restart(self):
        text = recovery_instructions()
        self.assertIn("desapareceu com o runtime", text)
        self.assertIn("restaura", text)


if __name__ == "__main__":
    unittest.main()
