"""LangGraph workflow: plan -> execute -> analyze -> report.

Optional LLM planning chooses from an allowlisted catalog; it cannot execute code.
"""
import json
import os
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from .cases import CATALOG, execute_case

class TestState(TypedDict, total=False):
    requirement: str
    selected_cases: list[str]
    results: list[dict]
    diagnosis: str
    report: str
    planner: str


def plan(state: TestState) -> dict:
    requirement = state['requirement']
    selected = list(CATALOG)
    planner = 'deterministic'
    if os.getenv('OPENAI_API_KEY') and os.getenv('USE_LLM', '0') == '1':
        from langchain_openai import ChatOpenAI
        from pydantic import BaseModel, Field
        class Selection(BaseModel):
            cases: list[str] = Field(description='IDs chosen from the available test cases')
        model = ChatOpenAI(model=os.getenv('OPENAI_MODEL', 'gpt-4o-mini'), temperature=0)
        answer = model.with_structured_output(Selection).invoke(
            f'Requirement: {requirement}\nChoose useful tests from these IDs: '
            f'{json.dumps({key: case.description for key, case in CATALOG.items()})}. '
            'Include boundary and negative tests. Return case IDs only.')
        selected = list(dict.fromkeys(key for key in answer.cases if key in CATALOG))
        if not selected:
            selected = list(CATALOG)
        planner = 'llm-assisted'
    return {'selected_cases': selected, 'planner': planner}


def execute(state: TestState) -> dict:
    return {'results': [execute_case(key) for key in state['selected_cases']]}


def analyze(state: TestState) -> dict:
    failures = [r for r in state['results'] if not r['passed']]
    if not failures:
        return {'diagnosis': 'All selected tests passed. No defect demonstrated.'}
    messages = []
    for r in failures:
        if r['id'] in ('discount', 'full_discount'):
            messages.append(f"{r['id']}: discount appears to be subtracted as a flat amount instead of a percentage")
        else:
            messages.append(f"{r['id']}: expected {r['expected']!r}, observed {r['observed']!r}")
    return {'diagnosis': '; '.join(messages)}


def report(state: TestState) -> dict:
    results = state['results']
    passed = sum(item['passed'] for item in results)
    lines = ['# Agentic Test Report', '', f"Requirement: {state['requirement']}",
             f"Planner: {state['planner']}", f'Passed: {passed}/{len(results)}', '',
             '| Case | Result | Expected | Observed |', '|---|---|---|---|']
    for item in results:
        lines.append(f"| {item['id']} | {'PASS' if item['passed'] else 'FAIL'} | {item['expected']} | {item['observed']} |")
    lines += ['', '## Analysis', state['diagnosis'], '',
              '## Next step', 'Review failed cases and fix the sample application before rerunning.']
    return {'report': '\n'.join(lines)}


def build_graph():
    builder = StateGraph(TestState)
    builder.add_node('plan', plan)
    builder.add_node('execute', execute)
    builder.add_node('analyze', analyze)
    builder.add_node('report', report)
    builder.add_edge(START, 'plan')
    builder.add_edge('plan', 'execute')
    builder.add_edge('execute', 'analyze')
    builder.add_edge('analyze', 'report')
    builder.add_edge('report', END)
    return builder.compile()
