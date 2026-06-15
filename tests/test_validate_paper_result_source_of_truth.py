import json
import shutil
from pathlib import Path

import pytest

from scripts.validate_paper_result_source_of_truth import validate


ROOT = Path(__file__).resolve().parents[1]


def copy_inputs(tmp_path: Path):
    paper = tmp_path / "main.tex"
    st = tmp_path / "result_source_of_truth.json"
    shutil.copy(ROOT / "paper_hard_eval_update_work/source/main.tex", paper)
    shutil.copy(ROOT / "docs/result_source_of_truth.json", st)
    return paper, st


def test_normal_pass():
    result = validate(
        ROOT,
        ROOT / "docs/result_source_of_truth.json",
        ROOT / "paper_hard_eval_update_work/source/main.tex",
    )
    assert result["status"] == "PASS"
    assert result["records"] > 50


def test_stale_paper_value_failure(tmp_path):
    paper, st = copy_inputs(tmp_path)
    text = paper.read_text(encoding="utf-8").replace("AFP-no-FiLM reaches F1 = 0.9927", "AFP-no-FiLM reaches F1 = 0.9999")
    paper.write_text(text, encoding="utf-8")
    with pytest.raises(AssertionError, match="0.9927"):
        validate(ROOT, st, paper)


def test_missing_source_artifact_failure(tmp_path):
    paper, st = copy_inputs(tmp_path)
    data = json.loads(st.read_text(encoding="utf-8"))
    data["records"][0]["source_file"] = "missing/source.json"
    st.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(AssertionError, match="missing source artifact"):
        validate(ROOT, st, paper)


def test_wrong_model_variant_failure(tmp_path):
    paper, st = copy_inputs(tmp_path)
    paper.write_text(paper.read_text(encoding="utf-8") + "\nAFP Full is the primary AFP model.\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="variant confusion"):
        validate(ROOT, st, paper)


def test_real_clause_scope_overclaim_failure(tmp_path):
    paper, st = copy_inputs(tmp_path)
    paper.write_text(paper.read_text(encoding="utf-8") + "\nWe collected 50 verified real-clause pairs.\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="50 verified"):
        validate(ROOT, st, paper)


def test_cached_end_to_end_mode_confusion_failure(tmp_path):
    paper, st = copy_inputs(tmp_path)
    paper.write_text(
        paper.read_text(encoding="utf-8") + "\nCached AFP and end-to-end PhoBERT are the same workload.\n",
        encoding="utf-8",
    )
    with pytest.raises(AssertionError, match="cached/end-to-end"):
        validate(ROOT, st, paper)
