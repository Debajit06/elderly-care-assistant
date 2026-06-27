# 🏥 Elderly Care Assistant 

![Cover Banner](assets/cover_banner.png)

An intelligent, secure, and compassionate AI assistant built with **Google Agent Development Kit (ADK) 2.0**. Designed to assist primary caregivers, families, and elderly individuals in managing day-to-day healthcare tasks, medication schedules, and emergency alerts.

---

## 🌟 Key Features

*   **Intelligent Orchestration:** Uses `gemini-2.5-flash` for high-quality, contextual reasoning and empathetic responses.
*   **Agentic Workflow Graph:** Implemented via ADK 2.0 `Workflow` with discrete, robust state transitions.
*   **Multi-Agent Routing:** Routes complex requests dynamically based on user intent.
*   **Human-in-the-Loop (HITL):** Automatically detects emergency/alert keywords and triggers an explicit approval workflow, ensuring sensitive actions are verified by a caregiver.
*   **Security & Safety:** Built-in security checkpoints to scrub PII (like Medicare numbers) and prevent prompt injection attacks before reaching the LLM.
*   **State Persistence:** Remembers contextual session data and human-approved overrides.

---

## 🏗️ Architecture

The application is structured as a stateful graph utilizing ADK 2.0 decorators. 

```mermaid
graph TD
    Start((User Input)) --> SC[Security Checkpoint Node]
    
    SC -- Detects PII / Injection --> Block[Reject Request]
    SC -- Clean Input --> CR[Coordinate Request Node]
    
    CR -- Detects Emergency/Alert --> HITL[Needs Approval Node]
    HITL --> HA[Handle Approval Node]
    HA -- Caregiver Approves --> LLM[Orchestrator Agent Node]
    HA -- Caregiver Rejects --> Reject[Reject Request]
    
    CR -- Safe Request --> LLM[Orchestrator Agent Node]
    
    LLM --> GR[Generate Response Node]
    GR --> End((Final Output))
```

### Components
1. **`security_checkpoint`**: Evaluates input against safety policies and redacts PII.
2. **`coordinate_request`**: Determines if the request is an emergency and dictates routing.
3. **`process_approval`**: Captures explicit approval/denial from the human caregiver.
4. **`orchestrator` (LlmAgent)**: The primary LLM that evaluates the user query and generates empathetic and accurate responses.

---

## 🚀 Getting Started

### Prerequisites
* Python 3.10+
* `uv` package manager (recommended)
* A valid Google Gemini API Key

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/elderly-care-assistant.git
   cd elderly-care-assistant
   ```

2. **Configure the Environment:**
   Update the `.env` file with your Gemini API key:
   ```env
   GOOGLE_API_KEY=your_actual_api_key_here
   GOOGLE_GENAI_USE_VERTEXAI=False
   GEMINI_MODEL=gemini-2.5-flash
   ```

3. **Start the ADK Development Server:**
   ```bash
   uv run adk web app --host 127.0.0.1 --port 18081
   ```

4. **Access the Playground:**
   Open your browser to `http://127.0.0.1:18081` to interact with the graph in the ADK Developer UI.

---

## 💡 Demo Scenarios

Check out the [DEMO_SCRIPT.txt](DEMO_SCRIPT.txt) for ready-to-use prompts to evaluate the workflow, including testing the Human-in-the-Loop capabilities and PII redaction!

---

*Built with ❤️ for the ADK AI Hackathon.*
