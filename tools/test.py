from tools.windows_ui import find_matching_controls

matches = find_matching_controls(
    title_query="notepad",
    name_query="File",
)

print(f"Matching controls: {len(matches)}")

for control in matches:
    print(
        control.window_text(),
        control.element_info.control_type,
    )