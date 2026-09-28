import subprocess


APPLICATIONS = {
    "calculator": "calc.exe",
    "notepad": "notepad.exe",
}


ALIASES = {
    "calc": "calculator",
    "windows calculator": "calculator",
    "text editor": "notepad",
    "notes":"notepad",
}


def _normalize_application_name(name: str) -> str:
    normalized_name = name.strip().lower()

    return ALIASES.get(
        normalized_name,
        normalized_name,
    )


def open_application(name: str) -> str:
    """Open an approved application by name."""
    normalized_name = _normalize_application_name(name)

    executable = APPLICATIONS.get(normalized_name)

    if executable is None:
        raise ValueError(
            f"Application is not approved: {name}"
        )

    subprocess.Popen([executable])

    return f"Opened application: {normalized_name}"

def list_available_applications() -> list[str]:
    """List the applications Jarvis is currently allowed to open."""
    return sorted(APPLICATIONS.keys())