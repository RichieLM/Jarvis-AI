from pathlib import Path

from ollama import chat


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

        if not image.is_file():
            raise ValueError(
                f"Path is not a file: {image_path}"
            )

        response = chat(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                    "images": [str(image)],
                }
            ],
            think=False,
            options={
                "num_ctx": 8192,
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