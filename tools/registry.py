from dataclasses import dataclass
from typing import Callable
from pathlib import Path
from Security.permission_manager import PermissionManager
from Security.path_policy import PathPolicy
from tools.screen import (
    analyze_screen,
    capture_screen,
)
from tools.filesystem import (
    create_directory,
    get_file_info,
    list_files,
    read_text_file,
    search_files,
    copy_file,
    move_file,
    rename_file,
    open_file,
)

from tools.applications import (
    list_available_applications,
    open_application,
)

from tools.system import (
    get_cpu_usage,
    get_disk_usage,
    get_memory_usage,
    get_system_info,
    list_processes,
    is_process_running,
)

from tools.permissions import Permission
from tools.windows_ui import (
    list_windows,
    inspect_window,
    find_control,
    open_notepad_file_menu,
    execute_ui_action,
)
from tools.ui_workflows import execute_ui_workflow

PATH_POLICY = PathPolicy(
    allowed_roots=[
        Path.home() / "Downloads",
    ]
)

PERMISSION_MANAGER = PermissionManager()

@dataclass
class ToolDefinition:
    function: Callable
    permission: Permission
    path_arguments: tuple[str, ...] = ()

TOOLS = {
    "list_files": ToolDefinition(
        function=list_files,
        permission=Permission.OBSERVE,
        path_arguments=("path",),
    ),

    "get_file_info": ToolDefinition(
        function=get_file_info,
        permission=Permission.OBSERVE,
        path_arguments=("path",),
    ),

    "read_text_file": ToolDefinition(
        function=read_text_file,
        permission=Permission.OBSERVE,
        path_arguments=("path",),
    ),

    "search_files": ToolDefinition(
        function=search_files,
        permission=Permission.OBSERVE,
        path_arguments=("directory",),
    ),

    "create_directory": ToolDefinition(
        function=create_directory,
        permission=Permission.CONFIRM,
        path_arguments=("path",),
    ),

    "copy_file": ToolDefinition(
        function=copy_file,
        permission=Permission.CONFIRM,
        path_arguments=("source", "destination"),
    ),

    "move_file": ToolDefinition(
        function=move_file,
        permission=Permission.CONFIRM,
        path_arguments=("source", "destination"),
    ),

    "rename_file": ToolDefinition(
        function=rename_file,
        permission=Permission.CONFIRM,
        path_arguments=("path",),
    ),

    "list_available_applications": ToolDefinition(
        function=list_available_applications,
        permission=Permission.OBSERVE,
    ),

    "open_application": ToolDefinition(
        function=open_application,
        permission=Permission.SAFE_ACTION,
    ),

    "get_system_info": ToolDefinition(
        function=get_system_info,
        permission=Permission.OBSERVE,
    ),

    "get_cpu_usage": ToolDefinition(
        function=get_cpu_usage,
        permission=Permission.OBSERVE,
    ),

    "get_memory_usage": ToolDefinition(
        function=get_memory_usage,
        permission=Permission.OBSERVE,
    ),

    "get_disk_usage": ToolDefinition(
        function=get_disk_usage,
        permission=Permission.OBSERVE,
    ),

    "list_processes": ToolDefinition(
        function=list_processes,
        permission=Permission.OBSERVE,
    ),

    "open_file": ToolDefinition(
        function=open_file,
        permission=Permission.SAFE_ACTION,
        path_arguments=("path",),
    ),

    "capture_screen": ToolDefinition(
        function=capture_screen,
        permission=Permission.OBSERVE,
    ),

    "analyze_screen": ToolDefinition(
        function=analyze_screen,
        permission=Permission.OBSERVE,
    ),

    "list_windows": ToolDefinition(
        function=list_windows,
        permission=Permission.OBSERVE,
    ),

    "inspect_window": ToolDefinition(
        function=inspect_window,
        permission=Permission.OBSERVE,
    ),

    "find_control": ToolDefinition(
        function=find_control,
        permission=Permission.OBSERVE,
    ),

    "open_notepad_file_menu": ToolDefinition(
        function=open_notepad_file_menu,
        permission=Permission.CONFIRM,
    ),

    "is_process_running": ToolDefinition(
        function=is_process_running,
        permission=Permission.OBSERVE,
    ),

    "execute_ui_action": ToolDefinition(
        function=execute_ui_action,
        permission=Permission.CONFIRM,
    ),

    "execute_ui_workflow": ToolDefinition(
        function=execute_ui_workflow,
        permission=Permission.CONFIRM,
    ),
}

def get_tools() -> list[Callable]:
    return [
        tool.function
        for tool in TOOLS.values()
    ]

def execute_tool(name: str, arguments: dict):
    tool = TOOLS.get(name)

    if tool is None:
        return f"Error: Unknown tool '{name}'"

    try:
        validated_arguments = arguments.copy()

        # Validate path arguments before requesting permission.
        for argument_name in tool.path_arguments:
            path = arguments.get(argument_name)

            if path is None:
                raise ValueError(
                    f"Missing path argument: {argument_name}"
                )

            validated_path = PATH_POLICY.validate(path)

            validated_arguments[argument_name] = str(
                validated_path
            )

        # Authorization is enforced inside the executor.
        allowed = PERMISSION_MANAGER.authorize(
            name,
            validated_arguments,
            tool.permission,
        )

        if not allowed:
            return "Action denied by user."

        # Execute only after successful authorization.
        return tool.function(**validated_arguments)

    except Exception as error:
        return f"Error while executing '{name}': {error}"


def get_permission(name: str) -> Permission | None:
    tool = TOOLS.get(name)

    if tool is None:
        return None

    return tool.permission