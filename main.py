from __future__ import annotations

import logging
import os
import sys

from langchain_core.messages import HumanMessage

from agent.graph import build_graph
from db.models import init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


def main() -> None:
    if not os.getenv("OPENAI_API_KEY"):
        sys.exit("Set OPENAI_API_KEY environment variable.")

    init_db()
    graph = build_graph()
    state = {"messages": []}

    print("🍳 Recipe Manager Agent")
    print("Type 'exit' to quit.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if user_input.lower() in {"exit", "quit"}:
            print("Bye!")
            break

        if not user_input:
            continue

        state["messages"].append(HumanMessage(content=user_input))
        result = graph.invoke(state)
        state = result

        print(f"Agent: {state['messages'][-1].content}\n")


if __name__ == "__main__":
    main()