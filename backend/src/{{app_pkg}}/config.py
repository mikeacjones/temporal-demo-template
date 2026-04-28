from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


# ---------------------------------------------------------------------------
# Settings model (populated from environment or API at runtime)
# ---------------------------------------------------------------------------


PresentationMode = Literal["simple", "detailed"]


class Settings(BaseModel):
    scenario: str = "happy-path"
    presentation_mode: PresentationMode = "simple"


settings = Settings()

# ---------------------------------------------------------------------------
# Global runtime state placeholder
# The wizard populates domain-specific state in Phase 4.
# ---------------------------------------------------------------------------

state: dict = {}
