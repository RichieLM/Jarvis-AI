from dataclasses import dataclass

from models.rectangle import Rectangle


@dataclass(frozen=True)
class ControlInfo:
    name: str
    control_type: str
    enabled: bool
    visible: bool
    bounds: Rectangle