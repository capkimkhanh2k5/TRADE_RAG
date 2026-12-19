"""Tests for cache-first HuggingFace snapshot resolution."""

import pytest

from rag.utils.hf import resolve_hf_snapshot


def test_resolve_hf_snapshot_uses_complete_local_cache(tmp_path, monkeypatch):
    snap = tmp_path / "snap"
    snap.mkdir()
    (snap / "config.json").write_text("{}")
    (snap / "model.safetensors").write_bytes(b"weights")

    calls = []

    def fake_snapshot_download(repo_id, **kwargs):
        calls.append((repo_id, kwargs))
        return str(snap)

    monkeypatch.setattr("huggingface_hub.snapshot_download", fake_snapshot_download)
    monkeypatch.delenv("HF_HUB_OFFLINE", raising=False)

    result = resolve_hf_snapshot("BAAI/bge-m3", revision="rev1", ignore_patterns=["*.onnx"])
    assert result == str(snap)
    assert len(calls) == 1
    assert calls[0][1]["local_files_only"] is True
    assert calls[0][1]["revision"] == "rev1"
    assert calls[0][1]["ignore_patterns"] == ["*.onnx"]


def test_resolve_hf_snapshot_falls_back_when_local_incomplete(tmp_path, monkeypatch):
    incomplete = tmp_path / "incomplete"
    incomplete.mkdir()
    (incomplete / "config.json").write_text("{}")

    complete = tmp_path / "complete"
    complete.mkdir()
    (complete / "config.json").write_text("{}")
    (complete / "pytorch_model.bin").write_bytes(b"weights")

    calls = []

    def fake_snapshot_download(repo_id, **kwargs):
        calls.append((repo_id, kwargs))
        if kwargs.get("local_files_only"):
            return str(incomplete)
        return str(complete)

    monkeypatch.setattr("huggingface_hub.snapshot_download", fake_snapshot_download)
    monkeypatch.delenv("HF_HUB_OFFLINE", raising=False)

    result = resolve_hf_snapshot("BAAI/bge-reranker-v2-m3")
    assert result == str(complete)
    assert [c[1]["local_files_only"] for c in calls] == [True, False]


def test_resolve_hf_snapshot_falls_back_on_cache_miss(tmp_path, monkeypatch):
    complete = tmp_path / "downloaded"
    complete.mkdir()
    (complete / "config.json").write_text("{}")
    (complete / "model.safetensors").write_bytes(b"weights")

    calls = []

    def fake_snapshot_download(repo_id, **kwargs):
        calls.append((repo_id, kwargs))
        if kwargs.get("local_files_only"):
            raise FileNotFoundError("not cached")
        return str(complete)

    monkeypatch.setattr("huggingface_hub.snapshot_download", fake_snapshot_download)
    monkeypatch.delenv("HF_HUB_OFFLINE", raising=False)

    result = resolve_hf_snapshot("Qwen/Qwen3-Reranker-0.6B")
    assert result == str(complete)
    assert [c[1]["local_files_only"] for c in calls] == [True, False]


def test_resolve_hf_snapshot_respects_hf_hub_offline_on_cache_miss(monkeypatch):
    calls = []

    def fake_snapshot_download(repo_id, **kwargs):
        calls.append((repo_id, kwargs))
        raise FileNotFoundError("not cached")

    monkeypatch.setattr("huggingface_hub.snapshot_download", fake_snapshot_download)
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")

    with pytest.raises(FileNotFoundError):
        resolve_hf_snapshot("BAAI/bge-m3")

    assert [c[1]["local_files_only"] for c in calls] == [True]
