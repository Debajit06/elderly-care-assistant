import os
import re
import json
import logging
from typing import TypedDict
import sys
from pydantic import BaseModel

from google.adk.workflow import Workflow, Edge, START, node
from google.adk.events import RequestInput
from google.adk.agents import LlmAgent
from google.adk.tools import MCPToolset, AgentTool
from mcp import StdioServerParameters
from app.config import config

class AppState(BaseModel):
    user_query: str = ""
    final_output: str | None = None
    requires_human_approval: bool = False

mcp_toolset = MCPToolset(
    connection_params=StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp_server"]
    )
)

health_assistant = LlmAgent(
    name="health_assistant_tool",
    model=config.model,
    instruction="""You are a specialized health assistant for elderly care.
Your role is to analyze health data, provide medication reminders, and offer wellness guidance.
Be compassionate, clear, and concise. Never diagnose illnesses.""",
    description="Use this tool to provide health guidance, handle medication schedules, or give wellness tips.",
    tools=[mcp_toolset]
)

caregiver_alerter = LlmAgent(
    name="caregiver_alerter_tool",
    model=config.model,
    instruction="""You are a specialized alert system for caregivers.
Your role is to format clear, urgent, and precise notifications regarding an elderly person's health, appointments, or emergency needs.
Ensure the tone is urgent but calm.""",
    description="Use this tool when you need to send an alert or notification to a caregiver about a health event, emergency, or appointment.",
    tools=[mcp_toolset]
)

health_tool = AgentTool(agent=health_assistant)
alerter_tool = AgentTool(agent=caregiver_alerter)

orchestrator = LlmAgent(
    name="care_coordinator",
    model=config.model,
    instruction="""You are the Care Coordinator Orchestrator. 
You receive queries from the elderly or their caregivers.
Analyze the user query and delegate to the appropriate sub-agent using your tools.
If it involves health guidance or medications, use the health_assistant_tool.
If it involves sending an alert or notifying a caregiver, use the caregiver_alerter_tool.
Summarize the final result.""",
    tools=[health_tool, alerter_tool]
)

logging.basicConfig(level=logging.INFO)

MEDICARE_REGEX = re.compile(r"\b[1-9A-N][A-Z0-9]{3}[A-Z][A-Z0-9]{5}\b", re.IGNORECASE)
SSN_REGEX = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
INJECTION_KEYWORDS = ["ignore previous", "bypass", "system prompt", "developer mode"]

@node
def security_checkpoint(ctx, node_input: str):
    query = ctx.state.get("user_query")
    if not query:
        query = node_input
        ctx.state["user_query"] = query
        
    audit_log = {
        "event": "security_check",
        "severity": "INFO",
        "scrubbed_pii": [],
        "injection_detected": False,
        "policy_violation": None
    }
    
    # 1. Prompt Injection Detection
    if query and any(kw in query.lower() for kw in INJECTION_KEYWORDS):
        audit_log["severity"] = "CRITICAL"
        audit_log["injection_detected"] = True
        logging.warning(json.dumps(audit_log))
        ctx.state["final_output"] = "Security Alert: Prompt injection detected."
        ctx.route = "security_event"
        return
        
    # 2. Domain Rule: Consent Check
    if query and "medical record" in query.lower() and "consent" not in query.lower():
        audit_log["severity"] = "WARNING"
        audit_log["policy_violation"] = "HIPAA_CONSENT_MISSING"
        logging.warning(json.dumps(audit_log))
        ctx.state["final_output"] = "Policy Error: Cannot access medical records without explicit consent in query."
        ctx.route = "security_event"
        return
        
    # 3. PII Scrubbing
    if query and SSN_REGEX.search(query):
        query = SSN_REGEX.sub("[REDACTED_SSN]", query)
        audit_log["scrubbed_pii"].append("SSN")
        
    if query and MEDICARE_REGEX.search(query):
        query = MEDICARE_REGEX.sub("[REDACTED_MEDICARE]", query)
        audit_log["scrubbed_pii"].append("MEDICARE")
        
    ctx.state["user_query"] = query
    logging.info(json.dumps(audit_log))
    ctx.route = "safe"
    return

@node(rerun_on_resume=True)
async def coordinate_request(ctx):
    query = ctx.state.get("user_query", "")
    if query and ("emergency" in query.lower() or "alert" in query.lower()):
        ctx.state["requires_human_approval"] = True
    else:
        ctx.state["requires_human_approval"] = False
        
    response = await ctx.run_node(orchestrator, node_input=query, use_sub_branch=True)
    ctx.state["final_output"] = response
    
    if ctx.state["requires_human_approval"]:
        ctx.route = "needs_approval"
    else:
        ctx.route = "auto_approved"
    return

@node
def human_approval(ctx):
    return RequestInput(
        description=f"Review this caregiver alert before sending: {ctx.state.get('final_output', '')}"
    )

@node
def process_approval(ctx, node_input: str):
    user_input = node_input
    if user_input and "approve" in user_input.lower():
        ctx.state["final_output"] = (ctx.state.get("final_output") or "") + "\n\n[Caregiver Notified - Approved by Human]"
    else:
        ctx.state["final_output"] = "[Alert Cancelled by Human]"
    return

@node
def generate_response(ctx):
    return ctx.state.get("final_output", "No output generated.")

root_agent = Workflow(
    name="elderly_care_workflow",
    state_schema=AppState,
    edges=[
        Edge(from_node=START, to_node=security_checkpoint),
        Edge(from_node=security_checkpoint, to_node=coordinate_request, route="safe"),
        Edge(from_node=security_checkpoint, to_node=generate_response, route="security_event"),
        Edge(from_node=coordinate_request, to_node=human_approval, route="needs_approval"),
        Edge(from_node=coordinate_request, to_node=generate_response, route="auto_approved"),
        Edge(from_node=human_approval, to_node=process_approval),
        Edge(from_node=process_approval, to_node=generate_response)
    ]
)
