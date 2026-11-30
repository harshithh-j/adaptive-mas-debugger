from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.graph.workflow import build_debug_graph
from app.models.llm import reset_llm_metrics, get_llm_metrics


app = FastAPI(
    title="Adaptive Multi-Agent Debugger",
    description=(
        "Adaptive Multi-Agent Reasoning with Dynamic "
        "Collaboration Selection for Automated Code Debugging"
    ),
    version="1.1.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TestCase(BaseModel):
    test_code: str = Field(min_length=1)


class DebugRequest(BaseModel):
    problem: str = Field(min_length=1)
    code: str = Field(min_length=1)
    test_cases: list[TestCase] = Field(min_length=1)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "Adaptive Multi-Agent Debugger",
    }


@app.post("/debug")
def debug(request: DebugRequest):

    # Reset LLM metrics
    reset_llm_metrics()

    # Convert test cases into dictionaries
    test_cases = [
        test_case.model_dump()
        for test_case in request.test_cases
    ]

    # Initial LangGraph state
    initial_state = {
        "problem": request.problem,
        "code": request.code,

        "analysis": "",

        "uncertainty": 0.0,
        "ambiguity": 0.0,
        "confidence": 0.0,

        "lines_of_code": 0,
        "functions": 0,
        "classes": 0,
        "loops": 0,
        "conditionals": 0,
        "branches": 0,
        "max_nesting_depth": 0,
        "parameters": 0,

        "complexity": 0.0,
        "escalation_score": 0.0,
        "collaboration_level": "",

        "bug_report": "",
        "specialist_review": "",
        "solution": "",

        "test_cases": test_cases,
        "execution_results": [],
        "tests_passed": 0,
        "tests_failed": 0,
        "execution_status": "",

        "correction_attempts": 0,

        # Actual workflow execution tracking
        "nodes_activated": [],

        "verification": "",
        "result": "",
    }

    # Build adaptive debugging graph
    graph = build_debug_graph()

    # Execute workflow
    final_state = graph.invoke(initial_state)

    # Collect LLM metrics
    metrics = get_llm_metrics()

    return {
        "problem": final_state["problem"],
        "code": final_state["code"],

        "analysis": final_state["analysis"],

        "complexity": final_state["complexity"],

        "complexity_features": {
            "lines_of_code": final_state["lines_of_code"],
            "functions": final_state["functions"],
            "classes": final_state["classes"],
            "loops": final_state["loops"],
            "conditionals": final_state["conditionals"],
            "branches": final_state["branches"],
            "max_nesting_depth": final_state["max_nesting_depth"],
            "parameters": final_state["parameters"],
        },

        "uncertainty": final_state["uncertainty"],
        "ambiguity": final_state["ambiguity"],
        "confidence": final_state["confidence"],

        "escalation_score": final_state["escalation_score"],
        "collaboration_level": final_state["collaboration_level"],

        "bug_report": final_state["bug_report"],
        "specialist_review": final_state["specialist_review"],
        "solution": final_state["solution"],

        "test_cases": final_state["test_cases"],

        "execution_status": final_state["execution_status"],
        "execution_results": final_state["execution_results"],
        "tests_passed": final_state["tests_passed"],
        "tests_failed": final_state["tests_failed"],

        "correction_attempts": final_state["correction_attempts"],

        "nodes_activated": final_state["nodes_activated"],

        "verification": final_state["verification"],
        "result": final_state["result"],

        "metrics": metrics,
    }