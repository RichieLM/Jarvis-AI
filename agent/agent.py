from ollama import chat

from tools.registry import (
    execute_tool,
    get_permission,
    get_tools,
)

class Agent:
    def __init__(
        self,
        model: str,
        system_prompt: str,
        max_steps: int = 10,
    ):
        self.model = model
        self.max_steps = max_steps

        self.messages = [
            {
                "role": "system",
                "content": system_prompt,
            }
        ]

    def run(self, user_input: str) -> str:
        self.messages.append(
            {
                "role": "user",
                "content": user_input,
            }
        )

        for step in range(self.max_steps):
            try:
                response = chat(
                    model=self.model,
                    messages=self.messages,
                    tools=get_tools(),
                    think=False,
                )

                print(
                    "[AGENT DEBUG]",
                    f"done_reason={response.done_reason}",
                    f"content={response.message.content!r}",
                    f"tool_calls={response.message.tool_calls!r}",
                )
            except Exception as error:
                return f"Agent error: {error}"

            self.messages.append(response.message)

            if not response.message.tool_calls:
                content = response.message.content

                if content and content.strip():
                    return content

                return (
                    "I couldn't complete the request. "
                    "The model stopped without providing a response. "
                    "The requested action may not be supported by "
                    "the currently registered tools."
                )

            for tool_call in response.message.tool_calls:
                name = tool_call.function.name
                arguments = tool_call.function.arguments

                print(f"[DEBUG] Step: {step + 1}/{self.max_steps}")
                print(f"[DEBUG] Tool: {name}")
                print(f"[DEBUG] Arguments: {arguments}")

                result = execute_tool(name, arguments)

                print(f"[DEBUG] Result: {result}")

                self.messages.append(
                    {
                        "role": "tool",
                        "tool_name": name,
                        "content": str(result),
                    }
                )
        return (
            "I couldn't complete the request within "
            f"{self.max_steps} steps."
        )