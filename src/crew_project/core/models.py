"""Named LLM and embedder profiles with role-based selection.

This module is intentionally additive. The current application does not import it
yet, so introducing it does not change the existing runtime behaviour.
Profiles keep only environment-variable names; secrets remain in ``.env``.
"""
from __future__ import annotations

import os
import threading
from pathlib import Path
from typing import Any

import yaml

KNOWN_PREFIXES = (
    "openai/",
    "groq/",
    "gemini/",
    "anthropic/",
    "ollama/",
    "huggingface/",
    "azure/",
    "deepseek/",
)

ROLES = (
    "search_queries_agent",
    "search_engine_agent",
    "web_scraping_agent",
    "procurement_report_author_agent",
    "evaluator",
)
DEFAULT_LLM_PROFILE = "main"
DEFAULT_EMBEDDER_PROFILE = "default"


def _safe_float(value: Any, default: float) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _safe_int(value: Any, default: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _default_registry_data() -> dict[str, Any]:
    """Build defaults compatible with the current configuration module."""
    return {
        "llms": {
            DEFAULT_LLM_PROFILE: {
                "model": os.getenv("LLM_MODEL_NAME", "deepseek-v4-flash"),
                "base_url": os.getenv(
                    "LLM_BASE_URL", "https://backend.sovereigneg.com/v1"
                ),
                "api_key_env": "GROQ_API_KEY",
                "temperature": _safe_float(os.getenv("LLM_TEMPERATURE", "0"), 0.0),
                "max_tokens": _safe_int(os.getenv("LLM_MAX_TOKENS", "4096"), 4096),
            }
        },
        "embedders": {
            DEFAULT_EMBEDDER_PROFILE: {
                "provider": "google-generativeai",
                "config": {"model_name": "gemini-embedding-001"},
                "api_key_env": "GEMINI_API_KEY",
            }
        },
        "roles": {role: DEFAULT_LLM_PROFILE for role in ROLES},
        "embedder": DEFAULT_EMBEDDER_PROFILE,
    }


def _validate_data(data: dict[str, Any]) -> None:
    """Validate the minimum profile shape before it is used to build clients."""
    llms = data.get("llms")
    embedders = data.get("embedders")
    roles = data.get("roles")

    if not isinstance(llms, dict) or not llms:
        raise ValueError("models.yaml must define at least one LLM profile.")
    if not isinstance(embedders, dict) or not embedders:
        raise ValueError("models.yaml must define at least one embedder profile.")
    if not isinstance(roles, dict):
        raise ValueError("models.yaml 'roles' must be a mapping.")

    for name, profile in llms.items():
        if not isinstance(profile, dict) or not str(profile.get("model", "")).strip():
            raise ValueError(f"LLM profile '{name}' must define a model.")
        _safe_float(profile.get("temperature", 0), 0.0)
        _safe_int(profile.get("max_tokens", 4096), 4096)

    for name, profile in embedders.items():
        if not isinstance(profile, dict) or not str(profile.get("provider", "")).strip():
            raise ValueError(f"Embedder profile '{name}' must define a provider.")

    for role, profile_name in roles.items():
        if profile_name not in llms:
            raise ValueError(
                f"Role '{role}' references unknown LLM profile '{profile_name}'."
            )

    embedder_name = data.get("embedder")
    if embedder_name not in embedders:
        raise ValueError(f"Unknown embedder profile '{embedder_name}'.")


def build_llm_from_profile(profile: dict[str, Any]):
    """Build a CrewAI LLM from one profile."""
    from crewai import LLM  # lazy import keeps this module additive

    model = str(profile.get("model", "")).strip()
    if not model:
        raise ValueError("LLM profile is missing 'model'.")
    base_url = str(profile.get("base_url") or "").strip() or None
    if base_url and not model.startswith(KNOWN_PREFIXES):
        model = f"openai/{model}"

    env_name = str(profile.get("api_key_env") or "").strip()
    api_key = os.getenv(env_name, "") if env_name else ""
    kwargs: dict[str, Any] = {
        "model": model,
        "api_key": api_key,
        "temperature": _safe_float(profile.get("temperature", 0), 0.0),
        "max_tokens": _safe_int(profile.get("max_tokens", 4096), 4096),
    }
    if base_url:
        kwargs["base_url"] = base_url
    return LLM(**kwargs)


def build_embedder_from_profile(profile: dict[str, Any]) -> dict[str, Any] | None:
    """Build a CrewAI embedder config, returning None when a required key is absent."""
    env_name = str(profile.get("api_key_env") or "").strip()
    config = dict(profile.get("config") or {})
    if env_name:
        api_key = os.getenv(env_name, "").strip()
        if not api_key:
            return None
        config["api_key"] = api_key
    return {"provider": profile["provider"], "config": config}


class ModelRegistry:
    """Load profiles, resolve role mappings, and cache constructed LLM clients."""

    def __init__(self, path: Path | None = None):
        self._path = Path(path) if path else None
        self._lock = threading.RLock()
        self._data: dict[str, Any] = {}
        self._llm_cache: dict[str, Any] = {}
        self.load_error: str | None = None
        self.reload()

    def reload(self) -> None:
        """Reload profiles; invalid files fall back to safe defaults and are reported."""
        with self._lock:
            self._llm_cache.clear()
            self.load_error = None
            data = _default_registry_data()
            if self._path and self._path.exists():
                try:
                    loaded = yaml.safe_load(self._path.read_text(encoding="utf-8")) or {}
                    if not isinstance(loaded, dict):
                        raise ValueError("models.yaml root must be a mapping.")
                    for key in ("llms", "embedders", "roles"):
                        if key in loaded:
                            data[key] = loaded[key]
                    if "embedder" in loaded:
                        data["embedder"] = loaded["embedder"]
                    _validate_data(data)
                except Exception as exc:
                    self.load_error = f"{type(exc).__name__}: {exc}"
                    data = _default_registry_data()
            self._data = data

    def llm_profiles(self) -> list[str]:
        with self._lock:
            return list(self._data["llms"].keys())

    def embedder_profiles(self) -> list[str]:
        with self._lock:
            return list(self._data["embedders"].keys())

    def role_profiles(self) -> dict[str, str]:
        """Return a copy of the configured role-to-LLM profile mapping."""
        with self._lock:
            return {
                role: self.profile_for_role(role)
                for role in ROLES
            }

    def embedder_profile(self) -> str:
        """Return the active embedder profile name."""
        with self._lock:
            return str(self._data.get("embedder", DEFAULT_EMBEDDER_PROFILE))

    def profile_details(self, kind: str, name: str) -> dict[str, Any]:
        """Return a copy of one LLM or embedder profile."""
        if kind not in ("llms", "embedders"):
            raise ValueError("Profile kind must be 'llms' or 'embedders'.")
        with self._lock:
            profile = self._data[kind].get(name)
            if profile is None:
                raise ValueError(f"Unknown {kind[:-1]} profile '{name}'.")
            return dict(profile)

    def save_profile(self, kind: str, name: str, profile: dict[str, Any]) -> None:
        """Create or update one profile and persist the complete registry safely."""
        if kind not in ("llms", "embedders"):
            raise ValueError("Profile kind must be 'llms' or 'embedders'.")
        clean_name = str(name or "").strip()
        if not clean_name or any(char in clean_name for char in "/\\"):
            raise ValueError("Profile name must be a non-empty simple name.")
        if not isinstance(profile, dict):
            raise ValueError("Profile data must be a mapping.")

        with self._lock:
            data = dict(self._data)
            data[kind] = dict(self._data[kind])
            data[kind][clean_name] = dict(profile)
            _validate_data(data)
            self._persist_data(data)

    def delete_profile(self, kind: str, name: str) -> None:
        """Delete an unused profile; referenced or last profiles are protected."""
        if kind not in ("llms", "embedders"):
            raise ValueError("Profile kind must be 'llms' or 'embedders'.")
        with self._lock:
            if name not in self._data[kind]:
                raise ValueError(f"Unknown {kind[:-1]} profile '{name}'.")
            if len(self._data[kind]) <= 1:
                raise ValueError("Cannot delete the last profile of this kind.")
            if kind == "llms" and name in self._data["roles"].values():
                raise ValueError("Cannot delete an LLM profile assigned to a role.")
            if kind == "embedders" and name == self._data.get("embedder"):
                raise ValueError("Cannot delete the active embedder profile.")

            data = dict(self._data)
            data[kind] = dict(self._data[kind])
            del data[kind][name]
            _validate_data(data)
            self._persist_data(data)

    def _persist_data(self, data: dict[str, Any]) -> None:
        """Validate and atomically write registry data; caller holds the lock."""
        if self._path is None:
            raise ValueError("Model registry has no configuration path.")
        self._path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self._path.with_suffix(self._path.suffix + ".tmp")
        temp_path.write_text(
            yaml.safe_dump(data, allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )
        temp_path.replace(self._path)
        self._llm_cache.clear()
        self.reload()

    def save_assignments(
        self,
        role_profiles: dict[str, str],
        embedder_profile: str | None = None,
    ) -> None:
        """Validate and persist role/embedder assignments, then reload the cache."""
        with self._lock:
            if self._path is None:
                raise ValueError("Model registry has no configuration path.")
            unknown_roles = set(role_profiles) - set(ROLES)
            if unknown_roles:
                raise ValueError(f"Unknown role(s): {', '.join(sorted(unknown_roles))}")
            unknown_llms = set(role_profiles.values()) - set(self._data["llms"])
            if unknown_llms:
                raise ValueError(
                    f"Unknown LLM profile(s): {', '.join(sorted(unknown_llms))}"
                )
            selected_embedder = embedder_profile or self.embedder_profile()
            if selected_embedder not in self._data["embedders"]:
                raise ValueError(f"Unknown embedder profile '{selected_embedder}'.")

            data = dict(self._data)
            data["roles"] = dict(self._data["roles"])
            data["roles"].update(role_profiles)
            data["embedder"] = selected_embedder
            _validate_data(data)

            self._persist_data(data)

    def profile_for_role(self, role: str) -> str:
        with self._lock:
            name = self._data["roles"].get(role, DEFAULT_LLM_PROFILE)
            if name not in self._data["llms"]:
                name = DEFAULT_LLM_PROFILE
            if name not in self._data["llms"]:
                name = next(iter(self._data["llms"]))
            return name

    def get_llm(self, role: str):
        profile_name = self.profile_for_role(role)
        with self._lock:
            if profile_name not in self._llm_cache:
                self._llm_cache[profile_name] = build_llm_from_profile(
                    self._data["llms"][profile_name]
                )
            return self._llm_cache[profile_name]

    def get_embedder(self) -> dict[str, Any] | None:
        with self._lock:
            profile_name = self._data.get("embedder")
            profile = self._data["embedders"].get(profile_name)
            return build_embedder_from_profile(profile) if profile else None


_registry: ModelRegistry | None = None


def get_registry() -> ModelRegistry:
    """Return the lazy singleton using the project's existing config directory."""
    global _registry
    if _registry is None:
        from crew_project.core.paths import CONFIG_DIR

        _registry = ModelRegistry(CONFIG_DIR / "models.yaml")
    return _registry
