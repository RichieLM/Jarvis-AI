from enum import Enum

class Permission(Enum):
    OBSERVE = "observe"
    SAFE_ACTION = "safe_action"
    CONFIRM = "confirm"
    DANGEROUS = "dangerous"
