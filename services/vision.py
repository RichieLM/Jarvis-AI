from pathlib import Path
from PIL import Image
from ollama import chat

SCREEN_ANALYSIS_PROMPT = """
You analyze screenshots of a Windows desktop.

Answer the user's question using only visible evidence.

Rules:
- Do not guess filenames, project names, or function names.
- Do not infer code from the application's appearance.
- If text cannot be read clearly, say "Not readable".
- Do not claim something is clearly visible unless you
  can identify the exact text shown.
- Keep your response short and factual.
"""

class VisionService:
    def __init__(
        self,
        model: str = "qwen3-vl:4b",
    ):
        self.model = model

    def analyze_image(
        self,
        image_path: str,
        prompt: str,
    ) -> str:
        image = Path(image_path)

        if not image.exists():
            raise FileNotFoundError(
                f"Image does not exist: {image_path}"
            )

        with Image.open(image) as original:
            resized = original.copy()
            resized.thumbnail((1920, 1080))

            resized_path = image.with_name(
                "vision_input.png"
            )

            resized.save(resized_path)

        if not image.is_file():
            raise ValueError(
                f"Path is not a file: {image_path}"
            )

        response = chat(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": SCREEN_ANALYSIS_PROMPT,
                },
                {
                    "role": "user",
                    "content": prompt,
                    "images": [str(resized_path)],
                }
            ],
            think=False,
            options={
                "num_ctx": 12288,
                "num_predict": 2048,
                "temperature": 0,
            },
        )
        print(
            "[VISION DEBUG] "
            f"done_reason={response.done_reason}, "
            f"prompt_tokens={response.prompt_eval_count}, "
            f"generated_tokens={response.eval_count}"
        )

        print(
            "[VISION DEBUG] "
            f"content_length={len(response.message.content or '')}, "
            f"thinking_length={len(response.message.thinking or '')}"
        )
        content = response.message.content

        if not content or not content.strip():
            raise RuntimeError(
                "Vision model returned an empty response. "
                f"Stop reason: {response.done_reason}. "
                f"Prompt tokens: {response.prompt_eval_count}. "
                f"Generated tokens: {response.eval_count}."
            )

        return content