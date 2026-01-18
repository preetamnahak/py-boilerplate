from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, ClassVar, Dict, Generic, TypeVar, Type

from pydantic import BaseModel

P = TypeVar("P", bound=BaseModel)      # payload model type
R = TypeVar("R", bound=BaseModel)      # result model type (optional but nice)

class ITask(ABC, Generic[P, R]):
    payload_model: ClassVar[Type[P]]
    result_model: ClassVar[Type[R]]

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        # Validate/parse payload into the correct model for this task
        payload_obj = self.payload_model.model_validate(payload)

        # Run typed implementation
        result_obj = self._run(payload_obj)

        # Convert to dict for external callers
        return result_obj.model_dump()

    @abstractmethod
    def _run(self, payload: P) -> R:
        """Implement your task logic with a strongly-typed payload."""
        raise NotImplementedError
