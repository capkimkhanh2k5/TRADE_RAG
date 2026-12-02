"""Cross-platform hardware auto-detection (NVIDIA CUDA, Apple Silicon MPS, All-Core CPU)."""

from __future__ import annotations

import logging
import os
from typing import Any, Dict, Optional

logger = logging.getLogger("ai_rag.hardware")


def resolve_device(override: Optional[str] = None) -> str:
    """Resolve optimal compute device: cuda -> mps -> cpu, with safe fallback to cpu."""
    import torch

    raw = str(override if override is not None else os.getenv("RAG_DEVICE", "auto")).strip().lower()
    if raw in {"", "auto"}:
        if torch.cuda.is_available():
            return "cuda"
        if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            return "mps"
        return "cpu"

    if raw.startswith("cuda"):
        if torch.cuda.is_available():
            return raw
        logger.warning("Requested device '%s' but CUDA is unavailable; falling back to CPU.", raw)
        return "cpu"

    if raw == "mps":
        if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            return "mps"
        logger.warning("Requested device 'mps' but Apple MPS is unavailable; falling back to CPU.")
        return "cpu"

    if raw == "cpu":
        return "cpu"

    logger.warning("Unrecognized device '%s'; auto-detecting.", raw)
    return resolve_device("auto")


def resolve_cpu_threads(override: Optional[str] = None) -> int:
    """Resolve PyTorch intra-op CPU thread count: 'auto' uses all visible CPU cores."""
    cpu_count = max(1, os.cpu_count() or 4)
    raw = str(override if override is not None else os.getenv("TORCH_NUM_THREADS", "auto")).strip().lower()
    if raw in {"", "auto", "0"}:
        return cpu_count
    try:
        val = int(raw)
        if val > 0:
            return min(val, cpu_count)
    except ValueError:
        pass
    return cpu_count


def configure_torch_runtime(override_threads: Optional[str] = None) -> Dict[str, Any]:
    """Configure PyTorch threads, TF32 on CUDA, and return live hardware capabilities."""
    import torch

    device = resolve_device()
    cpu_count = max(1, os.cpu_count() or 4)
    threads = resolve_cpu_threads(override_threads)

    try:
        torch.set_num_threads(threads)
    except Exception as exc:
        logger.debug("torch.set_num_threads(%d) skipped: %s", threads, exc)

    try:
        torch.set_num_interop_threads(max(1, min(4, threads // 2 or 1)))
    except Exception:
        pass

    cuda_avail = bool(torch.cuda.is_available())
    cuda_name = None
    if cuda_avail:
        try:
            cuda_name = torch.cuda.get_device_name(0)
            torch.backends.cuda.matmul.allow_tf32 = True
            torch.backends.cudnn.allow_tf32 = True
        except Exception as exc:
            logger.debug("CUDA TF32/name probe skipped: %s", exc)

    mps_avail = bool(hasattr(torch.backends, "mps") and torch.backends.mps.is_available())
    return {
        "device": device,
        "cpu_count": cpu_count,
        "torch_threads": int(torch.get_num_threads()),
        "cuda_available": cuda_avail,
        "cuda_name": cuda_name,
        "mps_available": mps_avail,
        "fp16_enabled": device != "cpu",
    }


def resolve_rerank_batch_size(backend: str, device: str, default_batch: int) -> int:
    """Choose optimal batch size per device unless explicitly overridden by RAG_RERANK_BATCH_SIZE."""
    raw = str(os.getenv("RAG_RERANK_BATCH_SIZE", "")).strip()
    if raw:
        try:
            val = int(raw)
            if val > 0:
                return val
        except ValueError:
            pass
    if device.startswith("cuda"):
        return 16
    if device == "mps":
        return 8
    return int(default_batch)
