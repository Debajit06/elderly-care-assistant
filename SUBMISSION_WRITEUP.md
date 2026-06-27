# Submission Write-Up: Elderly Care Assistant

## 1. Project Overview
The Elderly Care Assistant is a compassionate, highly reliable AI application built using Google Agent Development Kit (ADK) 2.0. The primary objective is to assist families and professional caregivers in managing the well-being of elderly individuals. From answering questions about daily medication schedules to handling emergency alerts, the AI acts as a 24/7 intelligent companion.

## 2. Technical Architecture & ADK 2.0 Adoption
The solution leverages the new ADK 2.0 Workflow and State schemas, moving away from monolithic LLM execution into a discrete, graph-based architecture:

- **Type-Safe State Management**: Replaced standard dictionaries with Pydantic `BaseModel` for the session state. This guarantees strict type adherence across all nodes.
- **Security Checkpoint Node**: An initial screening node that uses regex and keyword detection to scrub Personal Identifiable Information (PII) like "MEDICARE" numbers, and prevents prompt injection ("ignore previous instructions").
- **Intelligent Routing**: Based on the input, the graph determines if the request is routine (e.g., "What time is my medication?") or sensitive (e.g., "I feel dizzy, alert someone").
- **Human-in-the-Loop (HITL)**: Sensitive requests trigger an explicit pause in the workflow. A caregiver must provide approval before the system notifies emergency contacts.
- **LLM Orchestrator Sub-Branching**: Uses ADK 2.0's dynamic node spawning (`ctx.run_node`) to invoke the `gemini-2.5-flash` LLM as a dedicated sub-agent, maintaining clean boundaries between application logic and generative reasoning.

## 3. Impact & Innovation
By embedding a Human-in-the-Loop workflow and an early-stage security checkpoint natively into the graph execution, the Elderly Care Assistant showcases how ADK 2.0 allows developers to confidently deploy Generative AI in high-stakes environments like Healthcare. 

The architecture guarantees that LLM hallucinations cannot bypass critical logic paths (like dispatching an emergency alert without a caregiver's oversight) because the deterministic graph handles the routing before the LLM even sees the prompt.
