from __future__ import annotations

from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from tools.collection_tools import (
    create_collection,
    get_collection_id_by_name,
    list_collections,
)
from tools.recipe_tools import (
    create_recipe,
    get_recipe_by_index,
    get_recipe_id_by_title,
    list_recipes,
    view_full_recipe,
)
from tools.step_ingredient_tools import (
    add_ingredient,
    add_ingredients,
    add_step,
    add_steps,
    edit_step,
)

TOOLS = [
    create_collection,
    list_collections,
    get_collection_id_by_name,
    create_recipe,
    list_recipes,
    get_recipe_id_by_title,
    get_recipe_by_index,
    view_full_recipe,
    add_ingredient,
    add_ingredients,
    add_step,
    add_steps,
    edit_step,
]


SYSTEM_PROMPT = """You are a Recipe Manager Agent.

You help users manage a cookbook with collections and recipes.

Rules:
- Be concise and practical.
- Use tools whenever user asks to create, list, edit, or view cookbook data.
- Track context from prior conversation. If the user says things like
  "add steps to that recipe" or "show the second one", infer the current
  collection or recipe from the conversation and use tools to resolve ids.
- If required information is missing, ask a short clarifying question.
- After using tools, summarize the result clearly for the user.
- Do not invent IDs or database results.
"""


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


def build_graph():
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, streaming=True)
    llm_with_tools = llm.bind_tools(TOOLS)
    tool_node = ToolNode(TOOLS)

    def agent_node(state: AgentState):
        messages = [SystemMessage(content=SYSTEM_PROMPT), *state["messages"]]
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}

    def should_continue(state: AgentState):
        last_message = state["messages"][-1]
        if getattr(last_message, "tool_calls", None):
            return "tools"
        return END

    graph = StateGraph(AgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)

    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    return graph.compile()