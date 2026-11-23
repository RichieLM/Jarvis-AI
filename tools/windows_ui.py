import psutil
from pywinauto import Desktop

from models.control_info import ControlInfo
from models.rectangle import Rectangle
from models.window_errors import (
    AmbiguousWindowError,
    WindowNotFoundError,
)
from models.window_info import WindowInfo
from models.control_errors import (
    AmbiguousControlError,
    ControlNotFoundError,
)

INTERACTIVE_CONTROL_TYPES = {
    "Button",
    "CheckBox",
    "ComboBox",
    "Document",
    "Edit",
    "Hyperlink",
    "ListItem",
    "MenuItem",
    "RadioButton",
    "TabItem",
    "TreeItem",
}


def _get_process_name(
    process_id: int,
) -> str | None:
    """
    Get the executable name associated with a Windows
    process ID.
    """

    try:
        process = psutil.Process(process_id)
        return process.name()

    except (
        psutil.NoSuchProcess,
        psutil.AccessDenied,
    ):
        return None


def list_windows() -> list[WindowInfo]:
    """
    List visible top-level application windows.
    """

    desktop = Desktop(
        backend="uia",
    )

    windows = []

    for window in desktop.windows():
        title = window.window_text().strip()

        if not title:
            continue

        info = window.element_info
        process_id = info.process_id

        windows.append(
            WindowInfo(
                title=title,
                control_type=info.control_type,
                process_id=process_id,
                process_name=_get_process_name(
                    process_id
                ),
                automation_id=(
                    info.automation_id or ""
                ),
                class_name=(
                    info.class_name or ""
                ),
            )
        )

    return windows


def _find_window(query: str):
    """
    Find exactly one visible window by matching either
    its title or process name.

    Raises an error if no windows match or if multiple
    windows match.
    """

    desktop = Desktop(
        backend="uia",
    )

    normalized_query = (
        query.strip().lower()
    )

    matches = []

    for window in desktop.windows():
        title = (
            window.window_text()
            .strip()
            .lower()
        )

        process_id = (
            window.element_info.process_id
        )

        process_name = (
            _get_process_name(process_id)
            or ""
        ).lower()

        if (
            normalized_query in title
            or normalized_query in process_name
        ):
            matches.append(window)

    if not matches:
        raise WindowNotFoundError(
            f"No visible window found matching: {query}"
        )

    if len(matches) > 1:
        titles = [
            window.window_text()
            for window in matches
        ]

        raise AmbiguousWindowError(
            f"Multiple windows matched '{query}': "
            f"{titles}"
        )

    return matches[0]


def inspect_window(
    title_query: str,
) -> list[ControlInfo]:
    """
    Inspect visible interactive controls inside
    a visible application window.
    """

    window = _find_window(title_query)

    controls = []

    for control in window.descendants():
        name = control.window_text().strip()

        control_type = (
            control.element_info.control_type
        )

        try:
            enabled = control.is_enabled()
        except Exception:
            enabled = False

        try:
            visible = control.is_visible()
        except Exception:
            visible = False

        # We currently only care about controls
        # that are visible to the user.
        if not visible:
            continue

        # Ignore structural UI elements that are
        # not useful for interaction.
        if (
            control_type
            not in INTERACTIVE_CONTROL_TYPES
        ):
            continue

        # A Document's accessible name can contain
        # its entire contents. Do not treat those
        # contents as the control's identity.
        if control_type == "Document":
            name = "Document"

        rectangle = (
            control.element_info.rectangle
        )

        bounds = Rectangle(
            left=rectangle.left,
            top=rectangle.top,
            right=rectangle.right,
            bottom=rectangle.bottom,
        )

        controls.append(
            ControlInfo(
                name=name,
                control_type=control_type,
                enabled=enabled,
                visible=visible,
                bounds=bounds,
            )
        )

    return controls


def find_controls(
    title_query: str,
    name_query: str,
) -> list[ControlInfo]:
    """
    Find visible interactive controls by name inside
    a visible application window.
    """

    normalized_query = (
        name_query.strip().lower()
    )

    return [
        control
        for control in inspect_window(title_query)
        if (
            normalized_query
            in control.name.lower()
        )
    ]

def find_control(
    title_query: str,
    name_query: str,
) -> ControlInfo:
    """
    Resolve a control name to exactly one visible
    interactive control.

    Exact name matches are preferred over partial
    matches. Ambiguous or missing targets cause
    explicit errors.
    """

    matches = find_controls(
        title_query=title_query,
        name_query=name_query,
    )

    if not matches:
        raise ControlNotFoundError(
            f"No control matching '{name_query}' "
            f"was found in window '{title_query}'."
        )

    exact_matches = [
        control
        for control in matches
        if (
            control.name.strip().lower()
            == name_query.strip().lower()
        )
    ]

    if len(exact_matches) == 1:
        return exact_matches[0]

    if len(matches) > 1:
        descriptions = [
            (
                f"{control.control_type}: "
                f"{control.name}"
            )
            for control in matches
        ]

        raise AmbiguousControlError(
            f"Multiple controls matched "
            f"'{name_query}' in window "
            f"'{title_query}': "
            f"{descriptions}"
        )

    return matches[0]

def _find_control_element(
    title_query: str,
    name_query: str,
):
    """
    Resolve exactly one live UI Automation control.

    Exact name matches are preferred over partial matches.
    """

    window = _find_window(title_query)

    normalized_query = name_query.strip().lower()

    matches = []

    for control in window.descendants():
        name = control.window_text().strip()

        control_type = (
            control.element_info.control_type
        )

        try:
            visible = control.is_visible()
        except Exception:
            visible = False

        if not visible:
            continue

        if (
            control_type
            not in INTERACTIVE_CONTROL_TYPES
        ):
            continue

        if control_type == "Document":
            searchable_name = "document"
        else:
            searchable_name = name.lower()

        if normalized_query in searchable_name:
            matches.append(control)

    if not matches:
        raise ControlNotFoundError(
            f"No control matching '{name_query}' "
            f"was found in window '{title_query}'."
        )

    exact_matches = []

    for control in matches:
        name = control.window_text().strip()

        if (
            control.element_info.control_type
            == "Document"
        ):
            name = "Document"

        if (
            name.lower()
            == normalized_query
        ):
            exact_matches.append(control)

    if len(exact_matches) == 1:
        return exact_matches[0]

    if len(matches) > 1:
        descriptions = [
            (
                f"{control.element_info.control_type}: "
                f"{control.window_text().strip()}"
            )
            for control in matches
        ]

        raise AmbiguousControlError(
            f"Multiple controls matched "
            f"'{name_query}' in window "
            f"'{title_query}': "
            f"{descriptions}"
        )

    return matches[0]

def activate_control(
    title_query: str,
    name_query: str,
) -> str:
    """
    Activate an accessible Windows UI control.

    Currently supports menu items only.
    """
    control = _find_control_element(
        title_query,
        name_query,
    )

    if not control.is_visible():
        raise RuntimeError(
            f"Control '{name_query}' is not visible."
        )

    if not control.is_enabled():
        raise RuntimeError(
            f"Control '{name_query}' is disabled."
        )

    control_type = control.element_info.control_type

    if control_type != "MenuItem":
        raise ValueError(
            f"Unsupported control type: {control_type}"
        )

    control.select()

    return (
        f"Activation requested for '{control.window_text()}' "
        f"in window '{title_query}'."
    )

def open_notepad_file_menu() -> str:
    """
    Open Notepad's File menu and verify the result.
    """
    activate_control(
        title_query="notepad",
        name_query="File",
    )

    if not verify_notepad_file_menu():
        raise RuntimeError(
            "Notepad File menu activation could not be verified."
        )

    return "Verified: Notepad's File menu is open."

def verify_notepad_file_menu() -> bool:
    """
    Verify that the expected File menu commands
    are visible within the Notepad process.
    """
    expected = {"New tab", "Open", "Save as"}
    found = set()

    desktop = Desktop(backend="uia")

    for window in desktop.windows():
        try:
            process = psutil.Process(window.process_id())

            if process.name().lower() != "notepad.exe":
                continue

            for control in window.descendants(
                control_type="MenuItem"
            ):
                if control.is_visible():
                    name = control.window_text()

                    if name in expected:
                        found.add(name)

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
        ):
            continue

    return expected.issubset(found)

def inspect_control_actions(
    title_query: str,
    name_query: str,
) -> dict:
    """
    Inspect the automation methods exposed by a control.
    Does not interact with the control.
    """
    control = _find_control_element(
        title_query,
        name_query,
    )

    methods = [
        "invoke",
        "select",
        "toggle",
        "click_input",
        "set_edit_text",
        "set_focus",
    ]

    return {
        "name": control.window_text(),
        "control_type": control.element_info.control_type,
        "enabled": control.is_enabled(),
        "visible": control.is_visible(),
        "methods": {
            method: callable(getattr(control, method, None))
            for method in methods
        },
    }

CONTROL_ACTIONS = {
    "MenuItem": {"select"},
    "Button": {"invoke"},
    "CheckBox": {"toggle"},
    "Edit": {"set_edit_text"},
    "ComboBox": {"select"},
}

def validate_control_action(
    control_type: str,
    action: str,
) -> bool:
    """
    Validate whether an action is permitted
    for a particular UI control type.

    This function does not execute anything.
    """
    allowed_actions = CONTROL_ACTIONS.get(
        control_type,
        set(),
    )

    if action not in allowed_actions:
        raise ValueError(
            f"Action '{action}' is not permitted "
            f"for control type '{control_type}'."
        )

    return True

def validate_ui_action(
    title_query: str,
    name_query: str,
    action: str,
) -> dict:
    """
    Validate an action against exactly one UI control.

    Does not execute the action.
    """

    # 1. Resolve a unique control
    control = find_unique_control(
        title_query,
        name_query,
    )

    # 2. Identify its control type
    control_type = control.element_info.control_type

    # 3. Validate the proposed operation
    validate_control_action(
        control_type,
        action,
    )

    # 4. Check current control state
    if not control.is_enabled():
        raise RuntimeError(
            f"Control '{name_query}' is disabled."
        )

    if not control.is_visible():
        raise RuntimeError(
            f"Control '{name_query}' is not visible."
        )

    # 5. Return validated metadata
    return {
        "window": title_query,
        "control": control.window_text(),
        "control_type": control_type,
        "action": action,
        "validated": True,
    }

def find_matching_controls(
    title_query: str,
    name_query: str,
) -> list:
    """
    Find all controls matching a name within a window.

    Does not execute any UI action.
    """
    window = _find_window(title_query)

    matches = []

    for control in window.descendants():
        try:
            if (
                control.window_text().casefold()
                == name_query.casefold()
                and control.is_visible()
            ):
                matches.append(control)
        except Exception:
            continue

    return matches

def find_unique_control(
    title_query: str,
    name_query: str,
):
    """
    Return exactly one matching UI control.

    Reject zero or multiple matches.
    Does not perform any UI action.
    """
    matches = find_matching_controls(
        title_query,
        name_query,
    )

    if not matches:
        raise LookupError(
            f"No visible control named '{name_query}' "
            f"found in '{title_query}'."
        )

    if len(matches) > 1:
        raise AmbiguousControlError(
            f"Found {len(matches)} controls named "
            f"'{name_query}' in '{title_query}'."
        )

    return matches[0]


def execute_ui_action(
    title_query: str,
    name_query: str,
    action: str,
    value: str | None = None,
) -> dict:
    """
    Interact with a Windows application control.

    Use this tool after inspect_window identifies the target control.

    Arguments:
        title_query: Application window title, e.g. "Calculator".
        name_query: Exact accessible control name, e.g. "Seven".
        action: One of:
            "invoke" - press a Button.
            "select" - activate a MenuItem or select a ComboBox option.
            "toggle" - toggle a CheckBox.
            "set_edit_text" - replace text in an Edit control.
        value: Text to enter or ComboBox option to select.

    Examples:
        Calculator Seven button:
            title_query="Calculator"
            name_query="Seven"
            action="invoke"

        Notepad File menu:
            title_query="notepad"
            name_query="File"
            action="select"

    The action requires user authorization.
    """
    action = normalize_ui_action(action)

    allowed_actions = {
        "MenuItem": {"select"},
        "Button": {"invoke"},
        "CheckBox": {"toggle"},
        "Edit": {"set_edit_text"},
        "ComboBox": {"select"},
    }

    if not title_query.strip() or not name_query.strip():
        raise ValueError("Window and control names are required.")

    # Find the control, preferring exact matches over partial matches.
    control = _find_control_element(title_query, name_query)

    control_type = control.element_info.control_type

    if action not in allowed_actions.get(control_type, set()):
        raise ValueError(
            f"Action '{action}' is not supported "
            f"for control type '{control_type}'."
        )

    if not control.is_visible():
        raise RuntimeError("Control is not visible.")

    if not control.is_enabled():
        raise RuntimeError("Control is disabled.")

    if action in {"set_edit_text"} and value is None:
        raise ValueError(f"Action '{action}' requires a value.")

    if action == "select" and control_type == "ComboBox":
        if value is None:
            raise ValueError("ComboBox selection requires a value.")

    # Dispatch to the appropriate UI Automation method.
    if action == "invoke":
        control.invoke()

    elif action == "select":
        if control_type == "ComboBox":
            control.select(value)
        else:
            control.select()

    elif action == "toggle":
        control.toggle()

    elif action == "set_edit_text":
        control.set_edit_text(value)

    return {
        "window": title_query,
        "control": name_query,
        "control_type": control_type,
        "action": action,
        "status": "execution_requested",
    }

ACTION_ALIASES = {
    "click": "invoke",
    "press": "invoke",
    "invoke": "invoke",
    "select": "select",
    "toggle": "toggle",
    "type": "set_edit_text",
    "set_text": "set_edit_text",
    "set_edit_text": "set_edit_text",
}


def normalize_ui_action(action: str) -> str:
    normalized = action.strip().casefold()

    if normalized not in ACTION_ALIASES:
        raise ValueError(
            f"Unknown UI action '{action}'. "
            f"Supported actions: {list(ACTION_ALIASES)}"
        )

    return ACTION_ALIASES[normalized]