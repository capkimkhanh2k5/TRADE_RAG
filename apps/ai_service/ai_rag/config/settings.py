"""Typed runtime settings; process environment overrides the local .env file."""

import json
import math
import os
import re
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

try:
    from dotenv import dotenv_values, load_dotenv
except ImportError:  # pragma: no cover - fallback when running inside Frappe virtualenv
    def dotenv_values(dotenv_path=None) -> dict[str, str]:
        data: dict[str, str] = {}
        if dotenv_path and Path(dotenv_path).is_file():
            for line in Path(dotenv_path).read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                data[k.strip()] = v.strip().strip("'").strip('"')
        return data

    def load_dotenv(dotenv_path=None, override: bool = False) -> bool:
        for k, v in dotenv_values(dotenv_path).items():
            if override or k not in os.environ:
                os.environ[k] = v
        return True

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class ModelPreset:
    label: str
    model: str
    reasoning_effort: str


DEFAULT_MODEL_PRESET = "4-high"
MODEL_PRESETS = {
    "4-high": ModelPreset("Gemini 4 Hydrogen high", "gemini-4-hydrogen-high", "high"),
    "3.8-high": ModelPreset("Gemini 3.8 Tiered High", "gemini-3.8-flash-tiered", "high"),
    "3.5-lite-high": ModelPreset("Gemini 3.5 Lite High", "gemini-3.5-flash-lite", "high"),
    "120b": ModelPreset("GPT-OSS 120B", "gpt-oss-120b-medium", "medium"),
}


def _model_preset_overrides(key: str) -> dict[str, str]:
    if key not in MODEL_PRESETS:
        raise ValueError("Unknown model preset; choose " + ", ".join(MODEL_PRESETS))
    preset = MODEL_PRESETS[key]
    fallback = MODEL_PRESETS[DEFAULT_MODEL_PRESET if key == "3.5-lite-high" else "3.5-lite-high"]
    return {
        "model": preset.model,
        "reasoning_effort": preset.reasoning_effort,
        "fallback_model": fallback.model,
        "fallback_reasoning_effort": fallback.reasoning_effort,
    }


def load_environment(*, override: bool = False) -> None:
    load_dotenv(ROOT / ".env", override=override)


def parse_keys(raw: str) -> tuple[str, ...]:
    values = json.loads(raw) if raw.strip().startswith("[") else re.split(r"[,;\s]+", raw)
    if not isinstance(values, list) or any(not isinstance(k, str) for k in values):
        raise ValueError("GROQ_API_KEYS must contain strings")
    return tuple(dict.fromkeys(k.strip() for k in values if k.strip()))


def parse_output_tokens(raw: str) -> int | None:
    return None if raw.strip().lower() == "model" else int(raw)


@dataclass(frozen=True)
class GroqConfig:
    keys: tuple[str, ...] = field(repr=False)
    model: str = "qwen/qwen3.8-27b"
    fallback_model: str = "openai/gpt-oss-20b"
    moderation_model: str = "meta-llama/llama-prompt-guard-2-86m"
    max_input_chars: int = 8000
    max_output_tokens: int | None = None
    max_context_chars: int = 6000
    reasoning_effort: str = "medium"
    timeout_seconds: float = 60
    max_wait_seconds: float = 45
    temperature: float = 0.2

    def __post_init__(self):
        if not self.keys:
            raise ValueError("Set GROQ_API_KEYS in the local .env file")
        for name in ("model", "fallback_model", "moderation_model"):
            if not getattr(self, name).strip():
                raise ValueError(f"GROQ_{name.upper()} must not be empty")
        for name in ("max_input_chars", "max_context_chars"):
            if getattr(self, name) < 1:
                raise ValueError(f"GROQ_{name.upper()} must be positive")
        if self.max_output_tokens is not None and self.max_output_tokens < 1:
            raise ValueError("Groq output budget must be positive or use model limits")
        if self.reasoning_effort not in {"low", "medium", "high"}:
            raise ValueError("GROQ_REASONING_EFFORT must be low, medium or high")
        for name in ("timeout_seconds", "max_wait_seconds", "temperature"):
            if not math.isfinite(getattr(self, name)):
                raise ValueError(f"GROQ_{name.upper()} must be finite")
        if self.timeout_seconds <= 0 or self.max_wait_seconds < 0:
            raise ValueError("Groq timeout must be positive and wait must be nonnegative")
        if not 0 <= self.temperature <= 2:
            raise ValueError("GROQ_TEMPERATURE must be between 0 and 2")

    @classmethod
    def from_env(cls):
        load_environment()
        keys = parse_keys(os.getenv("GROQ_API_KEYS") or os.getenv("GROQ_API_KEY") or "")
        kwargs: dict[str, Any] = {"keys": keys}
        for name in ("model", "fallback_model", "moderation_model", "reasoning_effort"):
            kwargs[name] = os.getenv(f"GROQ_{name.upper()}", getattr(cls, name)).strip()
        for name in ("max_input_chars", "max_context_chars"):
            kwargs[name] = int(os.getenv(f"GROQ_{name.upper()}", str(getattr(cls, name))))
        kwargs["max_output_tokens"] = parse_output_tokens(
            os.getenv("GROQ_MAX_OUTPUT_TOKENS", "model")
        )
        for name in ("timeout_seconds", "max_wait_seconds", "temperature"):
            kwargs[name] = float(os.getenv(f"GROQ_{name.upper()}", str(getattr(cls, name))))
        return cls(**kwargs)


@dataclass(frozen=True)
class CLIProxyConfig:
    api_key: str = field(repr=False)
    base_url: str = "http://127.0.0.1:8317/v1"
    model: str = MODEL_PRESETS[DEFAULT_MODEL_PRESET].model
    aux_model: str = ""
    aux_reasoning_effort: str = "low"
    review_model: str = ""
    review_reasoning_effort: str = "low"
    fallback_model: str = "gemini-3.8-flash-tiered"
    fallback_reasoning_effort: str = "high"
    max_output_tokens: int | None = None
    reasoning_effort: str = "high"
    timeout_seconds: float = 90.0
    transport_retries: int = 2
    temperature: float = 0.2

    def __post_init__(self):
        url = urlsplit(self.base_url)
        if (
            url.scheme not in {"http", "https"}
            or not url.hostname
            or url.username is not None
            or url.password is not None
            or url.query
            or url.fragment
        ):
            raise ValueError("CLIPROXYAPI_BASE_URL must be an HTTP(S) API base without credentials")
        if not self.api_key.strip():
            raise ValueError(
                "Set CLIPROXYAPI_API_KEY or initialize the local CLIProxyAPI credentials"
            )
        if not self.model.strip() or (
            self.max_output_tokens is not None and self.max_output_tokens < 1
        ):
            raise ValueError("CLIProxyAPI requires a model and a positive output token budget")
        if not self.fallback_model.strip() or self.fallback_model == self.model:
            raise ValueError("CLIProxyAPI fallback model must be nonempty and distinct")
        if any(
            value not in {"low", "medium", "high"}
            for value in (
                self.reasoning_effort,
                self.fallback_reasoning_effort,
                self.aux_reasoning_effort,
                self.review_reasoning_effort,
            )
        ):
            raise ValueError("CLIPROXYAPI_REASONING_EFFORT must be low, medium or high")
        if not math.isfinite(self.timeout_seconds) or self.timeout_seconds <= 0:
            raise ValueError("CLIPROXYAPI_TIMEOUT_SECONDS must be finite and positive")
        if (
            isinstance(self.transport_retries, bool)
            or not isinstance(self.transport_retries, int)
            or not 0 <= self.transport_retries <= 2
        ):
            raise ValueError("CLIPROXYAPI_TRANSPORT_RETRIES must be 0, 1 or 2")
        if not math.isfinite(self.temperature) or not 0 <= self.temperature <= 2:
            raise ValueError("CLIPROXYAPI_TEMPERATURE must be between 0 and 2")

    def with_model_preset(self, key: str) -> "CLIProxyConfig":
        values = _model_preset_overrides(key)
        return replace(
            self,
            model=values["model"],
            reasoning_effort=values["reasoning_effort"],
            fallback_model=values["fallback_model"],
            fallback_reasoning_effort=values["fallback_reasoning_effort"],
        )

    @classmethod
    def from_env(cls, *, model_preset: str | None = None):
        load_environment()
        local = ROOT / "config/cliproxyapi/local/credentials.env"
        credentials = dotenv_values(local) if local.is_file() else {}
        values: dict[str, Any] = dict(
            api_key=os.getenv(
                "CLIPROXYAPI_API_KEY", credentials.get("CLIPROXYAPI_CLIENT_API_KEY") or ""
            ).strip(),
            base_url=os.getenv("CLIPROXYAPI_BASE_URL", cls.base_url).strip().rstrip("/"),
            model=os.getenv("CLIPROXYAPI_MODEL", cls.model).strip(),
            aux_model=os.getenv("CLIPROXYAPI_AUX_MODEL", cls.aux_model).strip(),
            aux_reasoning_effort=os.getenv(
                "CLIPROXYAPI_AUX_REASONING_EFFORT", cls.aux_reasoning_effort
            ).strip(),
            review_model=os.getenv("CLIPROXYAPI_REVIEW_MODEL", cls.review_model).strip(),
            review_reasoning_effort=os.getenv(
                "CLIPROXYAPI_REVIEW_REASONING_EFFORT", cls.review_reasoning_effort
            ).strip(),
            fallback_model=os.getenv("CLIPROXYAPI_FALLBACK_MODEL", cls.fallback_model).strip(),
            fallback_reasoning_effort=os.getenv(
                "CLIPROXYAPI_FALLBACK_REASONING_EFFORT", cls.fallback_reasoning_effort
            ).strip(),
            max_output_tokens=parse_output_tokens(
                os.getenv("CLIPROXYAPI_MAX_OUTPUT_TOKENS", "model")
            ),
            reasoning_effort=os.getenv(
                "CLIPROXYAPI_REASONING_EFFORT", cls.reasoning_effort
            ).strip(),
            timeout_seconds=float(
                os.getenv("CLIPROXYAPI_TIMEOUT_SECONDS", str(cls.timeout_seconds))
            ),
            transport_retries=int(
                os.getenv("CLIPROXYAPI_TRANSPORT_RETRIES", str(cls.transport_retries))
            ),
            temperature=float(os.getenv("CLIPROXYAPI_TEMPERATURE", str(cls.temperature))),
        )
        if model_preset is not None:
            values.update(_model_preset_overrides(model_preset))
        return cls(**values)


@dataclass(frozen=True)
class RAGGenerationConfig:
    model: str
    fallback_model: str
    max_input_chars: int | None
    max_context_chars: int | None
    fallback_models: tuple[str, ...] = ()
    use_model_token_limits: bool = False
    allow_fallback: bool = False


@dataclass(frozen=True)
class DatabaseConfig:
    password: str = field(repr=False)
    host: str = "127.0.0.1"
    port: int = 55432
    dbname: str = "hs_rag"
    user: str = "rag"

    def __post_init__(self):
        if not self.password:
            raise ValueError("Set RAG_DB_PASSWORD in the local .env file")
        if not 1 <= self.port <= 65535:
            raise ValueError("RAG_DB_PORT must be between 1 and 65535")

    @classmethod
    def from_env(cls):
        load_environment()
        return cls(
            password=os.getenv("RAG_DB_PASSWORD", ""),
            host=os.getenv("RAG_DB_HOST", cls.host),
            port=int(os.getenv("RAG_DB_PORT", str(cls.port))),
            dbname=os.getenv("RAG_DB_NAME", cls.dbname),
            user=os.getenv("RAG_DB_USER", cls.user),
        )
