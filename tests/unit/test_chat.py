import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from pocket_ai_cloud.backends.base import (
    BackendInfo,
    GenerationError,
    GenerationResult,
)
from pocket_ai_cloud.chat import ChatEngine, Conversation
from pocket_ai_cloud.ui import chat_loop_input


class FakeBackend:
    def __init__(self, loaded=True, fail=False):
        self.loaded = loaded
        self.fail = fail
        self.seen = []

    def is_loaded(self):
        return self.loaded

    def get_runtime_info(self):
        return BackendInfo(name="fake", available=True, version="0",
                           state="READY" if self.loaded else "EMPTY",
                           model_path="modelo.gguf" if self.loaded else None,
                           device="cpu")

    def generate_chat(self, messages, config):
        self.seen.append(messages)
        if self.fail:
            raise GenerationError("falhou")
        return GenerationResult(text="resposta", prompt_tokens=5,
                                completion_tokens=1, elapsed_seconds=0.1)


class TestConversation(unittest.TestCase):
    def test_no_silent_system_prompt(self):
        conv = Conversation()
        conv.add_user("oi")
        self.assertEqual(conv.to_messages(), [{"role": "user", "content": "oi"}])

    def test_explicit_system_prompt_and_clear(self):
        conv = Conversation(system_prompt="Sê breve.")
        conv.add_user("oi"); conv.add_assistant("olá")
        self.assertEqual(conv.to_messages()[0]["role"], "system")
        conv.clear()
        self.assertEqual(len(conv), 0)


class TestEngine(unittest.TestCase):
    def test_send_keeps_history(self):
        backend = FakeBackend()
        engine = ChatEngine(backend)
        engine.send("primeira")
        turn = engine.send("segunda")
        self.assertEqual(turn.assistant_text, "resposta")
        self.assertEqual(len(engine.conversation), 4)
        self.assertEqual(len(backend.seen[1]), 3)  # histórico completo enviado

    def test_empty_and_no_model(self):
        with self.assertRaises(GenerationError):
            ChatEngine(FakeBackend()).send("   ")
        with self.assertRaises(GenerationError):
            ChatEngine(FakeBackend(loaded=False)).send("oi")

    def test_failure_rolls_back_user_message(self):
        engine = ChatEngine(FakeBackend(fail=True))
        with self.assertRaises(GenerationError):
            engine.send("oi")
        self.assertEqual(len(engine.conversation), 0)

    def test_clear_keeps_model_loaded(self):
        backend = FakeBackend()
        engine = ChatEngine(backend)
        engine.send("oi")
        engine.clear()
        self.assertEqual(len(engine.conversation), 0)
        self.assertTrue(backend.is_loaded())


class TestFallbackLoop(unittest.TestCase):
    def test_input_loop_commands(self):
        inputs = iter(["oi", "limpar", "outra", "sair"])
        printed = []
        chat_loop_input(ChatEngine(FakeBackend()),
                        input_fn=lambda prompt: next(inputs),
                        print_fn=printed.append)
        joined = "\n".join(printed)
        self.assertIn("Modelo: resposta", joined)
        self.assertIn("Conversa limpa", joined)


if __name__ == "__main__":
    unittest.main()
