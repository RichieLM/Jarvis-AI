from pathlib import Path


class PathPolicy:
    def __init__(self, allowed_roots: list[Path]):
        self.allowed_roots = [
            root.resolve()
            for root in allowed_roots
        ]

    def is_allowed(self, path: str | Path) -> bool:
        resolved_path = Path(path).expanduser().resolve()

        return any(
            resolved_path == root
            or root in resolved_path.parents
            for root in self.allowed_roots
        )

    def validate(self, path: str | Path) -> Path:
        resolved_path = Path(path).expanduser().resolve()

        if not self.is_allowed(resolved_path):
            raise PermissionError(
                f"Path is outside Jarvis's allowed directories: "
                f"{resolved_path}"
            )

        return resolved_path