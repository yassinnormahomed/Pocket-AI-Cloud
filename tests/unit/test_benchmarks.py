import csv
import io
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from pocket_ai_cloud.backends.base import BackendInfo, GenerationResult
from pocket_ai_cloud.benchmarks import (
    export_csv,
    export_json,
    export_markdown,
    format_benchmark,
    run_benchmark,
)
from pocket_ai_cloud.config import PocketAIConfig
from pocket_ai_cloud.diagnostics import RuntimeDiagnostics
from pocket_ai_cloud.diagnostics.gpu import GPU_NOT_AVAILABLE, GpuInfo
from pocket_ai_cloud.diagnostics.memory import DiskInfo, MemoryInfo

CFG = PocketAIConfig(context_size=2048, max_output_tokens=64)


def fake_diag():
    return RuntimeDiagnostics(
        is_colab=False, os_name="Linux", python_version="3.12", architecture="x86_64",
        cpu_model="CPU Teste", logical_cpus=2,
        memory=MemoryInfo(total_bytes=16 * 1024**3, available_bytes=8 * 1024**3),
        disk=DiskInfo(path=".", total_bytes=100, free_bytes=50),
        gpu=GpuInfo(status=GPU_NOT_AVAILABLE),
    )


class FakeBackend:
    def __init__(self, fail=False):
        self.fail = fail

    def get_runtime_info(self):
        return BackendInfo(name="fake", available=True, version="1.0",
                           state="READY", model_path="modelo-q4_k_m.gguf", device="cpu")

    def generate_chat(self, messages, config):
        if self.fail:
            raise RuntimeError("sem memória")
        return GenerationResult(text="ok", prompt_tokens=10,
                                completion_tokens=50, elapsed_seconds=2.0)


class TestBenchmark(unittest.TestCase):
    def test_pass_records_conditions_and_tps(self):
        r = run_benchmark(FakeBackend(), CFG, scenario="curto",
                          quantization="Q4_K_M", diagnostics_fn=fake_diag)
        self.assertEqual(r.status, "PASS")
        self.assertEqual(r.tokens_per_second, 25.0)
        self.assertEqual(r.cpu_model, "CPU Teste")
        self.assertFalse(r.is_colab)
        self.assertIn("não é uma velocidade universal", format_benchmark(r))

    def test_failure_recorded_not_raised(self):
        r = run_benchmark(FakeBackend(fail=True), CFG, diagnostics_fn=fake_diag)
        self.assertEqual(r.status, "FAIL")
        self.assertIn("sem memória", r.error)

    def test_unknown_scenario(self):
        with self.assertRaises(ValueError):
            run_benchmark(FakeBackend(), CFG, scenario="enorme",
                          diagnostics_fn=fake_diag)

    def test_exports_round_trip(self):
        r = run_benchmark(FakeBackend(), CFG, diagnostics_fn=fake_diag)
        parsed = json.loads(export_json([r]))
        self.assertEqual(parsed[0]["status"], "PASS")
        rows = list(csv.DictReader(io.StringIO(export_csv([r]))))
        self.assertEqual(rows[0]["scenario"], "curto")
        self.assertIn("Benchmark PASS", export_markdown([r]))
        # sem segredos nos campos exportados
        self.assertNotIn("token", [k for k in parsed[0] if "auth" in k])


if __name__ == "__main__":
    unittest.main()
