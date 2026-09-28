from windows_ui import _find_control_element


control = _find_control_element(
    "First Idea Applications",
    "File",
)

print(control.window_text())
print(control.element_info.control_type)
print(control.rectangle())