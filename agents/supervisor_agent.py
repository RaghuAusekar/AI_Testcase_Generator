from typing import TypedDict, Dict, List, Any
from langgraph.graph import StateGraph, END

from agents.requirement_analyzer_agent import analyze_requirement
from agents.scenario_generator_agent import generate_scenarios
from agents.positive_test_agent import generate_positive_test_cases
from agents.negative_test_agent import generate_negative_test_cases
from agents.boundary_test_agent import generate_boundary_test_cases
from agents.edge_case_agent import generate_edge_cases
from agents.review_agent import review_and_finalize_test_cases

from utils.rag_utils import retrieve_relevant_context


class TestCaseState(TypedDict):
    requirement_text: str
    uploaded_document_text: str

    analysis: Dict[str, Any]
    rag_context: str
    scenarios: List[Dict[str, Any]]

    positive_cases: List[Dict[str, Any]]
    negative_cases: List[Dict[str, Any]]
    boundary_cases: List[Dict[str, Any]]
    edge_cases: List[Dict[str, Any]]

    final_test_cases: List[Dict[str, Any]]


def requirement_analyzer_node(state: TestCaseState):
    analysis = analyze_requirement(state["requirement_text"])
    state["analysis"] = analysis
    return state


def rag_context_node(state: TestCaseState):
    rag_context = retrieve_relevant_context(
        query=state["requirement_text"],
        document_text=state["uploaded_document_text"]
    )

    state["rag_context"] = rag_context
    return state


def scenario_generator_node(state: TestCaseState):
    scenarios = generate_scenarios(
        requirement_text=state["requirement_text"],
        analysis=state["analysis"],
        rag_context=state["rag_context"]
    )

    state["scenarios"] = scenarios
    return state


def positive_test_node(state: TestCaseState):
    positive_cases = generate_positive_test_cases(
        requirement_text=state["requirement_text"],
        analysis=state["analysis"],
        scenarios=state["scenarios"],
        rag_context=state["rag_context"]
    )

    state["positive_cases"] = positive_cases
    return state


def negative_test_node(state: TestCaseState):
    negative_cases = generate_negative_test_cases(
        requirement_text=state["requirement_text"],
        analysis=state["analysis"],
        scenarios=state["scenarios"]
    )

    state["negative_cases"] = negative_cases
    return state


def boundary_test_node(state: TestCaseState):
    boundary_cases = generate_boundary_test_cases(
        requirement_text=state["requirement_text"],
        analysis=state["analysis"],
        scenarios=state["scenarios"]
    )

    state["boundary_cases"] = boundary_cases
    return state


def edge_case_node(state: TestCaseState):
    edge_cases = generate_edge_cases(
        requirement_text=state["requirement_text"],
        analysis=state["analysis"],
        scenarios=state["scenarios"]
    )

    state["edge_cases"] = edge_cases
    return state


def review_node(state: TestCaseState):
    final_test_cases = review_and_finalize_test_cases(
        analysis=state["analysis"],
        positive_cases=state["positive_cases"],
        negative_cases=state["negative_cases"],
        boundary_cases=state["boundary_cases"],
        edge_cases=state["edge_cases"]
    )

    state["final_test_cases"] = final_test_cases
    return state


def build_supervisor_graph():
    graph = StateGraph(TestCaseState)

    graph.add_node("requirement_analyzer", requirement_analyzer_node)
    graph.add_node("rag_context_agent", rag_context_node)
    graph.add_node("scenario_generator", scenario_generator_node)
    graph.add_node("positive_test_agent", positive_test_node)
    graph.add_node("negative_test_agent", negative_test_node)
    graph.add_node("boundary_test_agent", boundary_test_node)
    graph.add_node("edge_case_agent", edge_case_node)
    graph.add_node("review_agent", review_node)

    graph.set_entry_point("requirement_analyzer")

    graph.add_edge("requirement_analyzer", "rag_context_agent")
    graph.add_edge("rag_context_agent", "scenario_generator")
    graph.add_edge("scenario_generator", "positive_test_agent")
    graph.add_edge("positive_test_agent", "negative_test_agent")
    graph.add_edge("negative_test_agent", "boundary_test_agent")
    graph.add_edge("boundary_test_agent", "edge_case_agent")
    graph.add_edge("edge_case_agent", "review_agent")
    graph.add_edge("review_agent", END)

    return graph.compile()


def run_supervisor(requirement_text, uploaded_document_text=""):
    supervisor_app = build_supervisor_graph()

    initial_state = {
        "requirement_text": requirement_text,
        "uploaded_document_text": uploaded_document_text,

        "analysis": {},
        "rag_context": "",
        "scenarios": [],

        "positive_cases": [],
        "negative_cases": [],
        "boundary_cases": [],
        "edge_cases": [],

        "final_test_cases": []
    }

    final_state = supervisor_app.invoke(initial_state)

    return final_state