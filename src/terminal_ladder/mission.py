from typing import List, Optional, Dict
from pydantic import BaseModel, Field
import yaml

class MissionPayload(BaseModel):
    setup: Optional[str] = None
    task: str
    validation: str
    hint: Optional[str] = None

class Mission(BaseModel):
    id: str
    title: str
    track: str
    level: int
    scenario: str
    payloads: Dict[str, MissionPayload]

    @classmethod
    def from_yaml(cls, yaml_content: str) -> "Mission":
        data = yaml.safe_load(yaml_content)
        return cls(**data)

    def get_payload(self, platform: str, shell: str) -> Optional[MissionPayload]:
        # Convert enums to strings if necessary
        p_val = getattr(platform, "value", platform)
        s_val = getattr(shell, "value", shell)
        
        # Try to find the most specific payload first
        # e.g., windows_pwsh, windows_powershell, unix_bash, etc.
        key = f"{p_val}_{s_val}"
        if key in self.payloads:
            return self.payloads[key]
        
        # Fallback to generic platform if available (e.g. windows, unix)
        if p_val == "windows" and "windows" in self.payloads:
            return self.payloads["windows"]
        if p_val in ["macos", "linux"] and "unix" in self.payloads:
            return self.payloads["unix"]
            
        return None
