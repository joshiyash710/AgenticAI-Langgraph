# 🤖 AgenticAI-LangGraph

> A hands-on collection of **Agentic AI workflows and patterns** built with [LangGraph](https://github.com/langchain-ai/langgraph) and [LangChain](https://github.com/langchain-ai/langchain) — from simple LLM nodes to Human-in-the-Loop chatbots and real-world multi-step agents.

<p align="left">
  <img src="https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/LangGraph-Agentic%20Workflows-6C3BC8?style=for-the-badge" />
  <img src="https://img.shields.io/badge/LangChain-v0.1%2B-2E8B57?style=for-the-badge" />
  <img src="https://img.shields.io/badge/LangSmith-Observability-FF6F00?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Jupyter-Notebooks-F37626?style=for-the-badge&logo=jupyter&logoColor=white" />
</p>

---

## 📌 Overview

This repository is a structured learning & experimentation ground for building **stateful, graph-based AI agents** using LangGraph. It covers foundational workflow patterns (sequential, conditional, parallel, iterative) all the way to production-ready agentic patterns like **Human-in-the-Loop (HITL)**, **prompt chaining**, and **multi-step reasoning agents**.

Each notebook is self-contained and progressively builds intuition for designing robust agentic systems.

---

## 📁 Repository Structure

```
AgenticAI-Langgraph/
│
├── 📒 Core Workflow Patterns
│   ├── llm_workflow.ipynb              # Basic LLM node in a LangGraph graph
│   ├── conditional_workflow.ipynb      # Routing logic with conditional edges
│   ├── parallel_workflow.ipynb         # Fan-out / fan-in parallel node execution
│   ├── iterative_workflow.ipynb        # Loop-based iterative refinement workflows
│   └── prompt_chaining_workflow.ipynb  # Sequential prompt chaining between nodes
│
├── 📒 Real-World Agents & Applications
│   ├── chatbot.ipynb                   # Stateful LangGraph chatbot with memory
│   ├── chatbot_with_hitl.ipynb         # Chatbot with Human-in-the-Loop interrupts
│   ├── bmi_workflow.ipynb              # Health-domain multi-step agent (BMI calc & advice)
│   ├── review_analysis_workflow.ipynb  # NLP pipeline: sentiment + structured review analysis
│   └── UPSC_Essay_workflow.ipynb       # Multi-stage essay generation agent for UPSC prep
│
├── 🗂️ chatbot/                         # Full-stack chatbot app (Python + HTML/CSS/JS)
├── 📄 langsmith-masterclass            # LangSmith tracing, evaluation & observability notes
└── .gitignore
```

---

## 🧠 Workflows & Concepts Covered

| Notebook | Pattern | Key Concepts |
|---|---|---|
| `llm_workflow.ipynb` | Sequential | StateGraph, nodes, edges, LLM invocation |
| `conditional_workflow.ipynb` | Conditional Routing | `add_conditional_edges`, decision nodes |
| `parallel_workflow.ipynb` | Parallel Execution | Fan-out, fan-in, concurrent node runs |
| `iterative_workflow.ipynb` | Loops / Cycles | Graph cycles, stopping conditions |
| `prompt_chaining_workflow.ipynb` | Prompt Chaining | Passing structured output between nodes |
| `chatbot.ipynb` | Stateful Agent | `MessagesState`, conversation memory |
| `chatbot_with_hitl.ipynb` | HITL Agent | `interrupt_before`, human approval gates |
| `bmi_workflow.ipynb` | Domain Agent | Multi-step health reasoning pipeline |
| `review_analysis_workflow.ipynb` | NLP Agent | Sentiment classification + structured analysis |
| `UPSC_Essay_workflow.ipynb` | Long-form Generation | Multi-stage essay drafting & refinement |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- [Jupyter Notebook / JupyterLab](https://jupyter.org/install)
- API keys for your chosen LLM provider (OpenAI / Groq / Anthropic)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/joshiyash710/AgenticAI-Langgraph.git
cd AgenticAI-Langgraph

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install langgraph langchain langchain-openai langchain-groq langsmith python-dotenv
```

### Environment Setup

Create a `.env` file in the root directory:

```env
OPENAI_API_KEY=your_openai_key_here
GROQ_API_KEY=your_groq_key_here
LANGCHAIN_API_KEY=your_langsmith_key_here
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=AgenticAI-LangGraph
```

### Run Notebooks

```bash
jupyter notebook
```

Open any `.ipynb` file and run cells sequentially. Each notebook is fully self-contained.

---

## 🔍 Highlights

### 🔄 Human-in-the-Loop (HITL)
`chatbot_with_hitl.ipynb` demonstrates how to **pause graph execution** at a node, surface the current state to a human for approval or editing, and then resume — a critical pattern for safe agentic systems.

### 🧵 Prompt Chaining
`prompt_chaining_workflow.ipynb` shows how to pass structured outputs from one LLM node as input to the next, enabling complex multi-step reasoning without a single monolithic prompt.

### ✍️ UPSC Essay Agent
`UPSC_Essay_workflow.ipynb` is a real-world multi-stage agent that plans, drafts, and refines a long-form essay — a strong demonstration of iterative agentic generation.

### 📊 LangSmith Observability
The `langsmith-masterclass` folder covers tracing, evaluation datasets, and run monitoring — essential for debugging and evaluating production agents.

---

## 🛠️ Tech Stack

| Technology | Role |
|---|---|
| **LangGraph** | Stateful graph-based agent orchestration |
| **LangChain** | LLM abstraction, prompt templates, tools |
| **LangSmith** | Tracing, evaluation & observability |
| **OpenAI / Groq** | LLM backends |
| **Python** | Core language |
| **Jupyter Notebooks** | Experimentation & documentation |
| **HTML / CSS / JS** | Frontend for the chatbot app |

---

## 📖 Learning Path (Recommended Order)

1. `llm_workflow.ipynb` — Understand the graph primitives
2. `conditional_workflow.ipynb` — Add decision-making
3. `parallel_workflow.ipynb` — Run nodes concurrently
4. `iterative_workflow.ipynb` — Build loops & cycles
5. `prompt_chaining_workflow.ipynb` — Chain LLM calls
6. `chatbot.ipynb` — Build a memory-aware chatbot
7. `chatbot_with_hitl.ipynb` — Add human oversight
8. `bmi_workflow.ipynb` / `review_analysis_workflow.ipynb` — Domain-specific agents
9. `UPSC_Essay_workflow.ipynb` — Complex multi-stage agent
10. `langsmith-masterclass` — Observe and evaluate

---

## 🤝 Contributing

Contributions are welcome! Feel free to open issues or PRs for:
- New workflow patterns (e.g., multi-agent subgraphs, tool-calling agents)
- Additional domain-specific agent examples
- Documentation improvements

---

## 👤 Author

**Yash Joshi**
- 🌐 Portfolio: [joshiyash710.github.io](https://joshiyash710.github.io)
- 💼 LinkedIn: [linkedin.com/in/yashjoshi710](https://linkedin.com/in/yashjoshi710)
- 🐙 GitHub: [github.com/joshiyash710](https://github.com/joshiyash710)

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).

---

<p align="center">
  <i>Built with curiosity and a passion for frontier Agentic AI systems 🚀</i>
</p>
