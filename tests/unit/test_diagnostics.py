import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from pocket_ai_cloud.diagnostics import (
    GPU_DETECTED,
    GPU_INFORMATION_UNAVAILABLE,
    GPU_NOT_AVAILABLE,
    collect_runtime_diagnostics,
    format_diagnostics,
)
from pocket_ai_cloud.diagnostics.gpu import detect_gpu, parse_nvidia_smi_csv
from pocket_ai_cloud.diagnostics.memory import DiskInfo, parse_meminfo

MEMINFO = "MemTotal:       16384000 kB\nMemFree:         1024000 kB\nMemAvailable:    8192000 kB\n"
CPUINFO = "processor\t: 0\nmodel name\t: Intel(R) Xeon(R) CPU @ 2.20GHz\n"
BIG_DISK = DiskInfo(path=".", total_bytes=100 * 1024**3, free_bytes=50 * 1024**3)


def runner_ok(stdout):
    return lambda args: subprocess.CompletedProcess(args, 0, stdout=stdout, stderr="")


def runner_fail(args):
    return subprocess.CompletedProcess(args, 9, stdout="", stderr="no device")


class TestMemory(unittest.TestCase):
    def test_parse_meminfo(self):
        mem = parse_meminfo(MEMINFO)
        self.assertEqual(mem.total_bytes, 16384000 * 1024)
        self.assertEqual(mem.available_bytes, 8192000 * 1024)
        self.assertEqual(mem.used_bytes, mem.total_bytes - mem.available_bytes)

    def test_parse_meminfo_partial(self):
        mem = parse_meminfo("MemTotal: 4096000 kB\n")
        self.assertIsNotNone(mem.total_bytes)
        self.assertIsNone(mem.available_bytes)
        self.assertIsNone(mem.used_bytes)

    def test_parse_meminfo_empty(self):
        mem = parse_meminfo("")
        self.assertIsNone(mem.total_bytes)
        self.assertIsNone(mem.available_bytes)


class TestGpu(unittest.TestCase):
    def test_no_nvidia_smi_means_not_available(self):
        gpu = detect_gpu(which=lambda name: None)
        self.assertEqual(gpu.status, GPU_NOT_AVAILABLE)

    def test_gpu_detected(self):
        gpu = detect_gpu(
            runner=runner_ok("Tesla T4, 15360, 15109, 535.104.05\n"),
            which=lambda name: "/usr/bin/nvidia-smi",
        )
        self.assertEqual(gpu.status, GPU_DETECTED)
        self.assertEqual(gpu.name, "Tesla T4")
        self.assertEqual(gpu.total_vram_bytes, 15360 * 1024**2)
        self.assertEqual(gpu.free_vram_bytes, 15109 * 1024**2)
        self.assertEqual(gpu.driver_version, "535.104.05")

    def test_nvidia_smi_failure_is_unavailable_not_crash(self):
        gpu = detect_gpu(runner=runner_fail, which=lambda name: "/usr/bin/nvidia-smi")
        self.assertEqual(gpu.status, GPU_INFORMATION_UNAVAILABLE)

    def test_nvidia_smi_missing_binary_at_runtime(self):
        def boom(args):
            raise FileNotFoundError("nvidia-smi")

        gpu = detect_gpu(runner=boom, which=lambda name: "/usr/bin/nvidia-smi")
        self.assertEqual(gpu.status, GPU_INFORMATION_UNAVAILABLE)

    def test_parse_garbage(self):
        self.assertEqual(parse_nvidia_smi_csv("").status, GPU_INFORMATION_UNAVAILABLE)
        self.assertEqual(
            parse_nvidia_smi_csv("GPU, N/A, N/A, N/A").status,
            GPU_INFORMATION_UNAVAILABLE,
        )


class TestCollect(unittest.TestCase):
    def test_cpu_only_runtime_never_fails(self):
        diag = collect_runtime_diagnostics(
            environ={},
            meminfo_text=MEMINFO,
            cpuinfo_text=CPUINFO,
            disk=BIG_DISK,
            gpu_runner=runner_fail,
            logical_cpus=2,
        )
        self.assertFalse(diag.is_colab)
        self.assertIn("RUNTIME_NOT_COLAB", diag.states)
        self.assertEqual(diag.cpu_model, "Intel(R) Xeon(R) CPU @ 2.20GHz")
        self.assertIn("CPU:", format_diagnostics(diag))

    def test_colab_with_gpu(self):
        diag = collect_runtime_diagnostics(
            environ={"COLAB_RELEASE_TAG": "release-colab-2026"},
            meminfo_text=MEMINFO,
            cpuinfo_text=CPUINFO,
            disk=BIG_DISK,
            gpu_runner=runner_ok("Tesla T4, 15360, 15109, 535.104.05\n"),
            logical_cpus=2,
        )
        # which() real pode não ter nvidia-smi local; nesse caso o estado é
        # GPU_NOT_AVAILABLE e o teste de parsing acima cobre a detecção.
        self.assertTrue(diag.is_colab)
        self.assertNotIn("RUNTIME_NOT_COLAB", diag.states)

    def test_ram_unavailable_and_disk_low_states(self):
        diag = collect_runtime_diagnostics(
            environ={"COLAB_GPU": "1"},
            meminfo_text="",
            cpuinfo_text="",
            disk=DiskInfo(path=".", total_bytes=10 * 1024**3, free_bytes=512 * 1024**2),
            gpu_runner=runner_fail,
            logical_cpus=1,
        )
        self.assertIn("RAM_INFORMATION_UNAVAILABLE", diag.states)
        self.assertIn("DISK_SPACE_LOW", diag.states)
        self.assertIn("DIAGNOSTICS_PARTIAL", diag.states)
        self.assertIn("desconhecido", format_diagnostics(diag))


if __name__ == "__main__":
    unittest.main()
