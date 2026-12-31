"""Read private local AI configuration without executing shell commands."""

from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import dotenv_values


@dataclass(frozen=True, repr=False)
class LLMConfig:
    """Resolve process settings before the project-local .env fallback."""

    api_key: str
    model: str
    base_url: str

    ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
    DEFAULT_BASE_URL = "https://api.openai.com/v1"
    ENV_KEYS = ("OM_LLM_API_KEY", "OM_LLM_MODEL", "OM_LLM_BASE_URL")

    # // Function Name : read
    # // Description   : Resolve only AI settings from the environment and local file.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : cls
    # // Output        : LLMConfig
    # // Date          : 01/01/2027
    @classmethod
    def read(cls):
        """Read on demand; do not overwrite or populate the process environment."""
        values = {key: os.environ[key] for key in cls.ENV_KEYS if key in os.environ}
        missing = [key for key in cls.ENV_KEYS if key not in values]
        if missing:
            try:
                file_values = dotenv_values(
                    dotenv_path=cls.ENV_FILE,
                    encoding="utf-8-sig",
                    interpolate=False,
                )
            except (OSError, UnicodeError):
                # An inaccessible or invalid local file must not disable manual solving.
                file_values = {}
            for key in missing:
                if file_values.get(key) is not None:
                    values[key] = file_values[key]

        return cls(
            api_key=values.get("OM_LLM_API_KEY", "").strip(),
            model=values.get("OM_LLM_MODEL", "").strip(),
            base_url=values.get("OM_LLM_BASE_URL", cls.DEFAULT_BASE_URL).strip(),
        )
