import os
import json
from dotenv import load_dotenv
from groq import Groq
from rich.console import Console
from rich.markdown import Markdown


# load environment variable
load_dotenv()

# Initialize Grok client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Rich console for better terminal UI
console = Console()

# chat history file
HISTORY_FILE = "chats/history.json"

# system prompt
SYSTEM_PROMPT = """
You are a helpful AI terminal assistant.
Answer clearly and concisely.
Use markdown formatting when useful.
"""


# Load Chat history
def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    
    with open(HISTORY_FILE, "r") as file:
        try:
            return json.load(file)
        except:
            return []
        

# save chat history
def save_history(history):
    with open(HISTORY_FILE, "w") as file:
        json.dump(history, file, indent=4)


# stream AI response
def stream_response(messages):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        temperature=0.7,
        stream=True
    )

    full_response = ""

    console.print("\n[bold green]AI:[/bold green] ", end="")

    for chunk in response:
        if chunk.choices[0].delta.content:
            content = chunk.choices[0].delta.content
            full_response += content
            console.print(content, end="")

    console.print("\n")

    return full_response


# Main chat loop
def main():
    console.print("[bold cyan]===================================[/bold cyan]")
    console.print("[bold cyan]      AI terminal assistant[/bold cyan]")
    console.print("[bold cyan]===================================[/bold cyan]\n")

    console.print("Type 'exit' to quit")
    console.print("Type 'clear' to clear chat history\n")

    history = load_history()

    while True:
        user_input = console.input("[bold yellow]You:[/bold yellow] ")

        # exit command
        if user_input.lower() == "exit":
            console.print("\n[bold red]Goodbye![/bold red]")
            break

        # clear history command
        if user_input.lower() == "clear":
            history = []
            save_history(history)
            console.print("[bold green]Chat history cleared.[/bold green]\n")
            continue

        # add user message
        history.append({
            "role": "user",
            "content": user_input
        })

        # messages sent to AI
        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ] + history

        try:
            ai_response = stream_response(messages)

            # save assistant response
            history.append({
                "role": "assistant",
                "content": ai_response
            })

            # save history to file
            save_history(history)

        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] {e}")


# run app
if __name__ == "__main__":
    main()