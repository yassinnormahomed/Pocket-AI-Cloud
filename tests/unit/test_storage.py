import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from pocket_ai_cloud.chat import Conversation
from pocket_ai_cloud.config import PocketAIConfig
from pocket_ai_cloud.storage import (
    ExportError,
    build_session_record,
    copy_to_drive,
    export_session_json,
    export_session_markdown,
    save_export,
)


def make_record():
    conv = Conversation()
    conv.add_user("Qual é a capital de Moçambique?")
    conv.add_assistant("Maputo.")
    return build_session_record(
        model={"repo": "Qwen/Qwen2.5-0.5B-Instruct-GGUF",
               "file": "qwen2.5-0.5b-instruct-q4_k_m.gguf",
               "license": "apache-2.0",
               "hf_token": "segredo-que-nao-pode-sair"},
        config=PocketAIConfig(),
        conversation=conv,
    )


class TestExport(unittest.TestCase):
    def test_json_round_trip_and_redaction(self):
        text = export_session_json(make_record())
        self.assertNotIn("segredo-que-nao-pode-sair", text)
        data = json.loads(text)
        self.assertEqual(data["messages"][1]["content"], "Maputo.")
        self.assertEqual(data["model"]["license"], "apache-2.0")

    def test_markdown_content(self):
        text = export_session_markdown(make_record())
        self.assertIn("**Tu:** Qual é a capital", text)
        self.assertIn("**Modelo:** Maputo.", text)
        self.assertNotIn("segredo", text)

    def test_save_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = save_export(make_record(), tmp, fmt="markdown")
            second = save_export(make_record(), tmp, fmt="markdown")
            self.assertNotEqual(first, second)
            self.assertTrue(first.exists() and second.exists())

    def test_token_count_fields_survive_redaction(self):
        # Regressão da validação no Colab: max_output_tokens e
        # completion_tokens são métricas, não credenciais.
        from pocket_ai_cloud.storage import redact
        data = redact({"max_output_tokens": 512, "completion_tokens": 40,
                       "hf_token": "segredo", "token": "segredo"})
        self.assertEqual(data, {"max_output_tokens": 512,
                                "completion_tokens": 40})

    def test_bad_format(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ExportError):
                save_export(make_record(), tmp, fmt="pdf")

    def test_drive_requires_confirmation_and_mount(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = save_export(make_record(), tmp, fmt="json")
            with self.assertRaises(ExportError):
                copy_to_drive(path, drive_root=tmp)  # sem confirmação
            with self.assertRaises(ExportError):
                copy_to_drive(path, drive_root=Path(tmp) / "sem-drive",
                              confirm=True)
            drive = Path(tmp) / "drive"
            drive.mkdir()
            destination = copy_to_drive(path, drive_root=drive, confirm=True)
            self.assertTrue(destination.exists())
            with self.assertRaises(ExportError):
                copy_to_drive(path, drive_root=drive, confirm=True)  # já existe


if __name__ == "__main__":
    unittest.main()
