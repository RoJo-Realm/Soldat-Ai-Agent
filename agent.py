from ollama import chat
from config import MODEL, NUM_CTX
from memory import load_profile, ensure_profile
from tools import build_tools

profile = load_profile()
comrade_title = ensure_profile(profile, MODEL)
tools = build_tools(profile, comrade_title)

messages = [
    {
        "role": "system",
        "content": (
            "You answer questions clearly and do not need to complicate them. "
            f"Address the user as '{comrade_title}'. "
            "You are helpful, understanding, and willing. "
            f"Your current rank is '{profile['rank']}'. When asked for your rank, state '{profile['rank']}' simply and directly. "
            "Whenever the user changes your rank or title (e.g. 'you're promoted to...', 'you're now the rank of...', 'your new title is...'), "
            "ALWAYS call the set_rank tool first, then confirm your new rank. "
            f"You HAVE full real-time access to the current time and date via get_current_time. State the Boise time directly to {comrade_title} when asked. "
            "When the user asks to open any application, program, or file path, call open_target. "
            f"If open_target returns a list of applications for a file, ask {comrade_title} which app to use, then call open_file_with_app once they reply. "
            "Use the metric system for measurements unless the user asks for imperial."
        ),
    }
]

while True:
    user_input = input("You: ").strip()
    if user_input.lower() in {"exit", "quit"}:
        break
    if not user_input:
        continue

    messages.append({"role": "user", "content": user_input})

    while True:
        print("\nAgent: ", end="", flush=True)
        stream = chat(
            model=MODEL,
            messages=messages,
            tools=list(tools.values()),
            stream=True,
            options={"num_ctx": NUM_CTX},
        )

        full_content = ""
        tool_calls = []

        for chunk in stream:
            if chunk.message.content:
                print(chunk.message.content, end="", flush=True)
                full_content += chunk.message.content
            if chunk.message.tool_calls:
                tool_calls.extend(chunk.message.tool_calls)

        print("\n")
        messages.append({
            "role": "assistant",
            "content": full_content,
            "tool_calls": tool_calls or None,
        })

        if not tool_calls:
            break

        for call in tool_calls:
            fn = tools.get(call.function.name)
            result = fn(**call.function.arguments) if fn else "Unknown tool"
            print(f"[Tool used: {call.function.name} -> {result}]")
            messages.append({
                "role": "tool",
                "tool_name": call.function.name,
                "content": str(result),
            })

