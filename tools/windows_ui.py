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