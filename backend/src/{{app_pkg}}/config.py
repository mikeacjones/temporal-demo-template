from __future__ import annotations

from pydantic import BaseModel


# ---------------------------------------------------------------------------
# Settings model (populated from environment or API at runtime)
# ---------------------------------------------------------------------------


class Settings(BaseModel):
    scenario: str = "happy_path"
    presentation_mode: bool = False


settings = Settings()

# ---------------------------------------------------------------------------
# Global runtime state placeholder
# The wizard populates domain-specific state in Phase 4.
# ---------------------------------------------------------------------------

state: dict = {}
