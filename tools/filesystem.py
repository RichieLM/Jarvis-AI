import shutil
from pathlib import Path
import os

def list_files(path: str) -> list[str]:
    """List the files and directories directly inside a directory."""
    folder = Path(path)

    if not folder.exists():
        return [f"Error: Path does not exist: {path}"]

    if not folder.is_dir():
        return [f"Error: Path is not a directory: {path}"]

    return [item.name for item in folder.iterdir()]

def get_file_info(path: str) -> dict:
    """Get information about a file or directory."""
    item = Path(path)

    if not item.exists():
        return {"error": f"Path does not exist: {path}"}

    stats = item.stat()

    return {
        "name": item.name,
        "path": str(item),
        "is_file": item.is_file(),
        "is_directory": item.is_dir(),
        "size_bytes": stats.st_size,
        "modified_time": stats.st_mtime,
    }

def read_text_file(path: str) -> str:
    """Read the contents of a text file."""
    file = Path(path)

    if not file.exists():
        return f"Error: File does not exist: {path}"

    if not file.is_file():
        return f"Error: Path is not a file: {path}"

    try:
        return file.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return f"Error: File is not a UTF-8 text file: {path}"

def search_files(
    directory: str,
    query: str,
) -> list[str]:
    """
    Search recursively for files and directories.

    The query may be plain text such as "resume",
    or a glob pattern such as "*.pdf" or "*.txt".
    """
    folder = Path(directory)

    if not folder.exists():
        raise FileNotFoundError(
            f"Directory does not exist: {directory}"
        )

    if not folder.is_dir():
        raise ValueError(
            f"Path is not a directory: {directory}"
        )

    if "*" in query or "?" in query:
        return [
            str(item)
            for item in folder.rglob(query)
        ]

    normalized_query = query.lower()

    return [
        str(item)
        for item in folder.rglob("*")
        if normalized_query in item.name.lower()
    ]

def create_directory(path: str) -> str:
    """Create a new directory."""
    folder = Path(path)

    if folder.exists():
        return f"Error: Path already exists: {path}"

    folder.mkdir(parents=True)

    return f"Created directory: {folder}"

def copy_file(source: str, destination: str) -> str:
    """Copy a file to a new location."""
    source_path, destination_path = _prepare_file_transfer(
        source,
        destination,
    )

    shutil.copy2(source_path, destination_path)

    return f"Copied {source_path} to {destination_path}"


def move_file(source: str, destination: str) -> str:
    """Move a file to a new location."""
    source_path, destination_path = _prepare_file_transfer(
        source,
        destination,
    )

    shutil.move(source_path, destination_path)

    return f"Moved {source_path} to {destination_path}"

def rename_file(path: str, new_name: str) -> str:
    """Rename a file without changing its parent directory."""
    file = Path(path)

    if not file.exists():
        return f"Error: File does not exist: {path}"

    if not file.is_file():
        return f"Error: Path is not a file: {path}"

    destination = file.with_name(new_name)

    if destination.exists():
        return f"Error: Destination already exists: {destination}"

    file.rename(destination)

    return f"Renamed {file.name} to {destination.name}"

def _prepare_file_transfer(
    source: str,
    destination: str,
) -> tuple[Path, Path]:
    source_path = Path(source)
    destination_path = Path(destination)

    if not source_path.exists():
        raise FileNotFoundError(
            f"Source does not exist: {source}"
        )

    if not source_path.is_file():
        raise ValueError(
            f"Source is not a file: {source}"
        )

    if destination_path.exists():
        raise FileExistsError(
            f"Destination already exists: {destination}"
        )

    destination_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    return source_path, destination_path

def open_file(path: str) -> str:
    """Open a file using its default Windows application."""
    file = Path(path)

    if not file.exists():
        raise FileNotFoundError(
            f"File does not exist: {path}"
        )

    if not file.is_file():
        raise ValueError(
            f"Path is not a file: {path}"
        )

    os.startfile(file)

    return f"Opened file: {file}"