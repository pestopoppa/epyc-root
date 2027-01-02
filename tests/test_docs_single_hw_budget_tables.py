"""Offline checks for the receipt-driven v15 release tables."""

import hashlib
import re
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.docs import generate_single_hw_budget_tables as budgets

CAPACITY_HEADER = (
    "Profile", "Model", "Weight quant", "KV K/V dtype", "VRAM ceiling / cap",
    "Expert residency", "Fit observation", "Peak memory", "Receipt",
)
PERFORMANCE_HEADER = (
    "Profile", "Workload", "Prefill tok/s", "Plain first tok/s", "Plain median tok/s",
    "DFlash2 first tok/s", "DFlash2 median tok/s", "Other reported decode tok/s", "Receipt",
)
DASH = "—"


def grids(markdown):
    tables = []
    for line in markdown.splitlines():
        if line.startswith("| Profile "):
            tables.append([])
        if line.startswith("| "):
            tables[-1].append(tuple(re.split(r"(?<!\\) \| ", line[2:-2])))
    assert len(tables) == 6
    for table, header in zip(tables, (CAPACITY_HEADER, PERFORMANCE_HEADER) * 3, strict=True):
        assert table[0] == header
        assert table[1] == ("---",) * len(header)
        assert all(len(row) == len(header) for row in table[2:])
    return [dict((row[0], row[1:]) for row in table[2:]) for table in tables]


def test_synthetic_schema_and_missing_measurements():
    profiles = [
        budgets.Profile(
            "v15.0", "gpu", "all-resident", model="model | variant", quant="Q4_K_M",
            kv="q8_0 / q4_0", gpus=1, experts=(10, 10), prefill=120.5, plain_first=0,
            dflash_median=55.5, source="fixture",
        ),
        budgets.Profile("v15.0", "cpu", "only RAM", gpus=0, plain_median=9.5),
        budgets.Profile(
            "v15.1", "hybrid", "partial", gpus=2, caps_mib=(32768, 49152),
            experts=(3, 10), peak="7 GiB VRAM card 0 / 8 GiB card 1 / 6 GiB host RAM",
        ),
        budgets.Profile("v15.1", "hybrid", "unmeasured"),
    ]
    doc = budgets.render("fixture host", profiles, budgets.replay_banner({}, {}), {})
    gpu, gpu_perf, cpu, cpu_perf, hybrid, hybrid_perf = grids(doc)
    assert gpu["v15.0 all-resident"] == (
        r"model \| variant", "Q4_K_M", "q8_0 / q4_0", "64 GiB physical (64 GiB/card); enforced —",
        "all experts resident (10/10 GPU experts)", DASH, DASH, "fixture",
    )
    assert gpu_perf["v15.0 all-resident"] == (
        DASH, "120.5", "0", DASH, DASH, "55.5", DASH, "fixture",
    )
    assert cpu["v15.0 only RAM"][3:5] == ("N/A", "CPU only; GPU experts N/A")
    assert cpu_perf["v15.0 only RAM"] == (DASH, DASH, DASH, "9.5", DASH, DASH, DASH, DASH)
    assert hybrid["v15.1 partial"][3:7] == (
        "128 GiB physical (64 GiB/card); enforced 32,768 MiB / 49,152 MiB",
        "partial residency (3/10 GPU experts)", DASH,
        "7 GiB VRAM card 0 / 8 GiB card 1 / 6 GiB host RAM",
    )
    assert hybrid["v15.1 unmeasured"] == hybrid_perf["v15.1 unmeasured"] == (DASH,) * 8


@pytest.mark.parametrize(
    ("gpu_count", "caps"),
    [(3, None), (-1, None), (1, ()), (2, (65537, None)), (1, (-1,)), (None, (32768,))],
)
def test_vram_ceiling_rejects_invalid_hardware_or_caps(gpu_count, caps):
    with pytest.raises(ValueError):
        budgets.vram_ceiling(gpu_count, caps)


def test_partial_cap_is_attributed_to_one_device():
    assert budgets.vram_ceiling(2, (65536, None)) == (
        "128 GiB physical (64 GiB/card); enforced 65,536 MiB / —"
    )
    assert budgets.vram_ceiling(0) == "N/A"
    assert budgets.vram_ceiling(None) == DASH


def test_replay_banner_requires_scoped_receipt_evidence():
    digest = "a" * 64
    parity = {"v15p0_sha": digest, "v15p1_off_sha": digest, "bit_exact_match": True}
    assert budgets.replay_banner({}, {}) == "**Replay determinism** — unmeasured"
    assert budgets.replay_banner({}, {"bit_exact_match": True}).endswith("unmeasured")
    assert budgets.replay_banner({}, {**parity, "v15p1_off_sha": "b" * 64}).endswith("unmeasured")
    assert budgets.replay_banner(
        {}, {**parity, "v15p1_off_sha": "b" * 64, "bit_exact_match": False},
    ).endswith("output SHA differed (Parity).")
    banner = budgets.replay_banner({"greedy_sha256": digest}, parity)
    assert "\n" not in banner
    assert "Cool-48T greedy smoke" in banner
    assert "Qwen4 StopHarm-OFF smoke matched output SHA" in banner
    assert banner.count(digest) == 2


def test_missing_receipt_rates_do_not_become_numeric_summaries():
    assert budgets.reported_rate("Plain", None, "smoke") is None
    assert budgets.reported_rate("Plain", 0, "smoke") == "Plain 0 (smoke)"


def test_local_receipt_requires_the_original_bytes(tmp_path):
    receipt = tmp_path / "receipt.json"
    original = b'{"pp512_tps": 12.5}\n'
    digest = hashlib.sha256(original).hexdigest()
    receipt.write_bytes(original)
    assert budgets.local_receipt(receipt, digest) == ({"pp512_tps": 12.5}, digest)
    receipt.write_bytes(original + b"\n")
    with pytest.raises(ValueError, match="expected SHA-256"):
        budgets.local_receipt(receipt, digest)


@pytest.mark.skipif(
    not budgets.RESEARCH_REPO.is_dir() or not budgets.CPU_RECEIPT.is_file(),
    reason="requires the local EPYC research Git objects and verified v15.0 CPU build receipt",
)
def test_real_receipts_reproduce_checked_in_release(tmp_path):
    script = Path(budgets.__file__)
    runs = [tmp_path / "first.md", tmp_path / "second.md"]
    for path in runs:
        subprocess.run([sys.executable, str(script), "--output", str(path)], check=True)
    artifact = budgets.ROOT / "docs/releases/single_hw_budget_tables_v15.md"
    assert runs[0].read_bytes() == runs[1].read_bytes() == artifact.read_bytes()

    doc = runs[0].read_text(encoding="utf-8")
    gpu, gpu_perf, cpu, cpu_perf, hybrid, hybrid_perf = grids(doc)
    assert gpu["v15.0 ROCWMMA ON pre-release assay"][-2:] == ("31.918 GiB VRAM", "Peak")
    assert gpu["v15.1 candidate BIFOCAL-off baseline"][2] == "q8_0 / q8_0"
    assert gpu_perf["v15.0 staged `b5d3b42398` OARSKV smoke"][1:3] == ("2500.07", DASH)
    assert gpu_perf["v15.1 candidate assay `0577a4790b` OFF replay"][2:6] == (
        DASH, DASH, "297.34", DASH,
    )
    assert gpu_perf["v15.1 candidate StopHarm enforce parity"][-2:] == (
        "Plain 27.7 / DFlash2 151.65 (parity case)", "Enforce",
    )
    cpu_id = "v15.0 production `bc695d6a00` Cool-48T"
    assert cpu[cpu_id][1:5] == ("Q4_K_M", DASH, "N/A", "CPU only; GPU experts N/A")
    assert cpu_perf[cpu_id][1:] == (
        "1022.43", DASH, DASH, DASH, DASH, "Plain 46.77 (tg128 summary)", "CPU",
    )
    assert hybrid == hybrid_perf == {f"{v} unmeasured": (DASH,) * 8 for v in ("v15.0", "v15.1")}
    assert doc.count("**Replay determinism**") == 1
    assert "f9eb04ca47bc40044a750f73b407fbef5cd085203f1318df3d5f0f3959ce99ac" in doc
    assert f"receipt SHA-256 `{budgets.CPU_RECEIPT_SHA256}`" in doc
    assert f"EIR `{budgets.V15P1_ASSAY}`" in doc
