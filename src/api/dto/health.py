"""Health check DTOs."""
from dataclasses import dataclass
from typing import Dict, Optional
from datetime import datetime


@dataclass
class HealthResponse:
    status: str
    timestamp: str
    service: str
    version: str
    dependencies: Optional[Dict[str, str]] = None
    
    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "timestamp": self.timestamp,
            "service": self.service,
            "version": self.version,
            "dependencies": self.dependencies or {}
        }


@dataclass
class DependencyStatus:
    name: str
    status: str
    message: Optional[str] = None
    
    def to_dict(self) -> dict:
        result = {"name": self.name, "status": self.status}
        if self.message:
            result["message"] = self.message
        return result
