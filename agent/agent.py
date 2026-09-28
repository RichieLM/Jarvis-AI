from ollama import chat

from tools.permissions import Permission
from Security.permission_manager import PermissionManager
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

        self.permission_manager = PermissionManager()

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
            except Exception as error:
                return f"Agent error: {error}"

            self.messages.append(response.message)

            if not response.message.tool_calls:
                return response.message.content

            for tool_call in response.message.tool_calls:
                name = tool_call.function.name
                arguments = tool_call.function.arguments

                print(f"[DEBUG] Step: {step + 1}/{self.max_steps}")
                print(f"[DEBUG] Tool: {name}")
                print(f"[DEBUG] Arguments: {arguments}")

                permission = get_permission(name)

                if permission is None:
                    result = f"Error: Unknown tool '{name}'"
                else:
                    allowed = self.permission_manager.authorize(
                        name,
                        arguments,
                        permission,
                    )

                    if allowed:
                        result = execute_tool(name, arguments)
                    else:
                        result = "Action denied by user."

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