""" Common schema. """

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class SafetyCheck(BaseModel):
    """Schema for safety checks."""
    is_safe_and_relevant: bool = Field(default=True)
    reasoning: str = Field(default="", description="Safety check reasoning")
