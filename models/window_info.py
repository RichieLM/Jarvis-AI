from dataclasses import dataclass


@dataclass(frozen=True)
class WindowInfo:
    title: str
    control_type: str
    process_id: int
    process_name: str | None
    automation_id: str
    class_name: str