"""Cache-first HuggingFace snapshot resolution to avoid offline/slow startup hangs."""

from __future__ import annotations

import logging
import os
from pathlib import Path

logger = logging.getLogger("ai_rag.hf")

_WEIGHT_PATTERNS = ("*.safetensors", "*.bin", "*.pt")


def _is_offline_forced() -> bool:
    return os.getenv("HF_HUB_OFFLINE", "").strip().lower() in {"1", "true", "yes"}


def _is_complete_snapshot(path: Path, required_config: str = "config.json") -> bool:
    """Verify a cached snapshot directory contains its config and at least one weight file."""
    if not path.is_dir():
        return False
    if not (path / required_config).is_file():
        return False
    return any(
        candidate.is_file()
        for pattern in _WEIGHT_PATTERNS
        for candidate in path.glob(pattern)
    )


def resolve_hf_snapshot(
    repo_id: str,
    *,
    revision: str | None = None,
    ignore_patterns: list[str] | None = None,
    required_config: str = "config.json",
) -> str:
    """Resolve a HuggingFace model snapshot from local cache first, falling back to hub download."""
    local_dir = Path(str(repo_id)).expanduser()
    if local_dir.is_dir():
        return str(local_dir)

    from huggingface_hub import snapshot_download

    try:
        local_path = snapshot_download(
            repo_id,
            revision=revision,
            ignore_patterns=ignore_patterns,
            local_files_only=True,
        )
        if _is_complete_snapshot(Path(local_path), required_config=required_config):
            logger.info(
                "Resolved %s (revision=%s) from local HuggingFace cache: %s",
                repo_id,
                revision or "default",
                local_path,
            )
            return local_path
        if _is_offline_forced():
            raise FileNotFoundError(
                f"Incomplete local snapshot for {repo_id} (revision={revision or 'default'}) at {local_path}"
            )
        logger.warning(
            "Local snapshot for %s (revision=%s) at %s is incomplete; falling back to online download.",
            repo_id,
            revision or "default",
            local_path,
        )
    except Exception as exc:
        if _is_offline_forced():
            raise
        logger.info(
            "Local cache miss for %s (revision=%s) (%s); downloading from HuggingFace Hub.",
            repo_id,
            revision or "default",
            exc,
        )

    return snapshot_download(
        repo_id,
        revision=revision,
        ignore_patterns=ignore_patterns,
        local_files_only=False,
    )
