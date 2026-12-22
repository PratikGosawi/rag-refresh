"""A small LangGraph agent with one tool: search the handbook.

The first search always happens and uses the question as asked. In early trials the model sometimes
refused without searching, which looked like a correct answer whenever the policy had been deleted.
After that first search the model can search again with its own words.
"""
import uuid

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_ollama import ChatOllama
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

PROMPT = (
    "You answer questions about the staff handbook of a company called Northfold. "
    "Always use the search_handbook tool before you answer, and use only what it returns. "
    "If the handbook doesn't answer the question, say \"The handbook doesn't cover this.\" "
    "Answer in one short sentence and write numbers as digits."
)
LATEST = (
    " Each result shows when it was last updated. Some results may be out of date. "
    "If results disagree, use only the most recently updated one."
)


def build(index, model: str = "qwen3:8b", dates: bool = False, reasoning: bool = False):
    seen = []

    @tool
    def search_handbook(query: str) -> str:
        """Search the staff handbook. Returns the most relevant passages."""
        hits = index.search(query)
        seen.append({"query": query, "hits": [{k: h[k] for k in ("doc", "section", "version", "score")} for h in hits]})
        return "\n\n".join(f"[{h['title']}" + (f", last updated {h['updated']}" if dates else "") + f"] {h['text']}" for h in hits)

    llm = ChatOllama(model=model, temperature=0, reasoning=reasoning, num_ctx=8192).bind_tools([search_handbook])
    system = SystemMessage(PROMPT + (LATEST if dates else ""))
    def first_search(state):
        call = {"name": "search_handbook", "args": {"query": state["messages"][-1].content}, "id": uuid.uuid4().hex}
        return {"messages": [AIMessage(content="", tool_calls=[call])]}

    g = StateGraph(MessagesState)
    g.add_node("first_search", first_search)
    g.add_node("model", lambda s: {"messages": [llm.invoke([system, *s["messages"]])]})
    g.add_node("tools", ToolNode([search_handbook]))
    g.add_edge(START, "first_search")
    g.add_edge("first_search", "tools")
    g.add_conditional_edges("model", tools_condition)
    g.add_edge("tools", "model")
    app = g.compile()

    def ask(question: str) -> dict:
        seen.clear()
        out = app.invoke({"messages": [HumanMessage(question)]}, {"recursion_limit": 12})
        return {"answer": out["messages"][-1].content.strip(), "searches": list(seen)}

    return ask
