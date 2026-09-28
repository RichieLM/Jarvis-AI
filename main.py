from pathlib import Path

from agent.agent import Agent

home = Path.home()
downloads = home / "Downloads"
documents = home / "Documents"
desktop = home / "Desktop"

system_prompt = (
    "You are Jarvis, a local AI assistant running on a Windows computer. "
    f"User home directory: {home}. "
    f"Downloads directory: {downloads}. "
    f"Documents directory: {documents}. "
    f"Desktop directory: {desktop}. "
    "Use available tools whenever information from the computer is required. "
    "Never claim that a computer action succeeded unless a tool result confirms it."
    "Never make claims about files, applications, processes, or the current "
    "state of the computer from memory or assumptions. Use the appropriate "
    "tool to verify current computer state. "
    "Never claim an action succeeded unless its tool result confirms success. "
    "If a tool returns an error, report the error or try an appropriate "
    "alternative tool instead of treating the error as evidence that the "
    "requested item does not exist."
)

jarvis = Agent(
    model="qwen3:8b",
    system_prompt=system_prompt,
)

while True:
    user_input = input("You > ")

    if user_input.lower() == "exit":
        print("Jarvis > Goodbye.")
        break

    response = jarvis.run(user_input)

    print(f"Jarvis > {response}")

