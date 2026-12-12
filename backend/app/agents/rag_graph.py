from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from app.services.answer_service import generate_answer
from app.services.retrieval_service import retrieve


class RagState(TypedDict, total=False):
    question: str
    chunks: list[dict]
    answer: str
    citations: list[dict]
    status: str


def search_node(state: RagState) -> dict:
    return {"chunks": retrieve(state["question"])}


def answer_node(state: RagState) -> dict:
    result = generate_answer(state["question"], state.get("chunks", []))
    cited = set(result["citation_ids"])
    citations = [chunk for chunk in state.get("chunks", []) if chunk["id"] in cited]
    return {"answer": result["answer"], "citations": citations, "status": "answered" if citations else "insufficient_evidence"}


builder = StateGraph(RagState)
builder.add_node("retrieve_relevant_chunks", search_node)
builder.add_node("generate_grounded_answer", answer_node)
builder.add_edge(START, "retrieve_relevant_chunks")
builder.add_edge("retrieve_relevant_chunks", "generate_grounded_answer")
builder.add_edge("generate_grounded_answer", END)
rag_graph = builder.compile()
