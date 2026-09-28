from pathlib import Path
from services.vision import VisionService
from PIL import ImageGrab


SCREENSHOT_DIRECTORY = (
    Path.home()
    / "Downloads"
    / "Jarvis"
    / "screenshots"
)

vision_service = VisionService()

def capture_screen() -> str:
    """
    Capture the current computer screen and return
    the screenshot file path.

    Use this when the user specifically wants a screenshot.
    """
    SCREENSHOT_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    screenshot_path = (
        SCREENSHOT_DIRECTORY
        / "current_screen.png"
    )

    screenshot = ImageGrab.grab(all_screens=True)

    screenshot.save(screenshot_path)

    return str(screenshot_path)

def analyze_screen(
    question: str = "Describe what is visible on the screen.",
) -> str:
    """Analyze the current screen and answer a question about what is visible."""
    screenshot_path = capture_screen()

    return vision_service.analyze_image(
        image_path=screenshot_path,
        prompt=question,
    )