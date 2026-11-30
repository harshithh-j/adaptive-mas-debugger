Adaptive Multi-Agent Reasoning with Dynamic Collaboration Selection for Automated Code Debugging

1. Project Overview

Automated code debugging using Large Language Models (LLMs) can help developers identify and correct programming errors. However, relying on a single LLM agent may produce unreliable corrections, while using multiple agents for every debugging task can introduce unnecessary computational overhead.

This project proposes an adaptive multi-agent reasoning system that dynamically determines the level of agent collaboration required for a debugging task.

The system analyses the complexity and uncertainty of a programming problem and selects an appropriate debugging strategy:

* Single-Agent Execution: For relatively simple debugging tasks.
* Limited Collaboration: For moderately complex debugging tasks.
* Full Collaboration: For complex or uncertain debugging tasks.

The system also incorporates execution-based verification and a retry mechanism to evaluate generated corrections.

Research Objective

To investigate whether adaptive agent collaboration can maintain debugging reliability while reducing computational overhead compared with fixed multi-agent debugging systems.

⸻

2. System Architecture

The system consists of multiple specialised components coordinated through a LangGraph workflow.

2.1 Components

Component	Responsibility
Code Analyst	Analyses the submitted code and identifies relevant structural information.
Adaptive Router	Determines the appropriate collaboration level using an escalation score.
Bug Finder	Investigates potential bugs and identifies likely root causes.
Specialist	Provides additional reasoning for complex debugging problems.
Debugger	Generates corrected Python code.
Verifier	Executes test cases and evaluates the generated correction.

2.2 Adaptive Routing

The adaptive router calculates an escalation score using four parameters:

* C: Code complexity
* U: Uncertainty
* A: Ambiguity
* Q: Confidence

The routing formula is:

[
E = 0.35C + 0.25U + 0.20A + 0.20(1-Q)
]

The current prototype uses the following thresholds:

Escalation Score	Routing Strategy
E < 0.35	Single-agent execution
0.35 ≤ E < 0.65	Limited collaboration
E ≥ 0.65	Full collaboration

These weights and thresholds are hand-designed initial parameters and are intended for further evaluation and calibration.

2.3 Verification and Self-Correction

After generating corrected code, the Verifier executes the supplied test cases.

The execution result determines whether the correction is accepted:

* PASSED: All supplied assertions pass.
* FAILED: One or more assertions fail.
* ERROR: An execution error occurs.
* NOT_VERIFIED: Verification cannot be performed.

Failed or erroneous corrections can trigger another debugging attempt, subject to the configured retry limit.

The current workflow permits up to two correction attempts.

⸻

3. Technology Stack

Technology	Purpose
Python	Core implementation
LangGraph	Agent workflow orchestration
FastAPI	Backend API
Ollama	Local LLM inference
Qwen2.5-Coder 7B Instruct	Code reasoning and generation
Abstract Syntax Tree (AST)	Code complexity analysis
HTML, CSS, JavaScript	Frontend
Pytest	Unit and integration testing
Pandas	Evaluation data processing
Matplotlib	Evaluation visualisation

⸻

4. Repository Structure

adaptive-mas-debugger/
│
├── app/
│   ├── agents/
│   │   └── debugger.py
│   ├── analysis/
│   │   └── complexity.py
│   ├── execution/
│   │   └── executor.py
│   ├── graph/
│   │   ├── nodes.py
│   │   ├── state.py
│   │   └── workflow.py
│   └── models/
│       └── llm.py
│
├── api/
│   └── main.py
│
├── evaluation/
│   ├── dataset.py
│   ├── metrics.py
│   ├── runner.py
│   ├── run_experiment.py
│   └── generate_report_assets.py
│
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── style.css
│
├── tests/
│
├── results/
│   ├── evaluation_results.json
│   ├── semester_1_backup/
│   └── semester_2/
│       └── report_assets/
│
├── requirements.txt
└── README.md

⸻

5. Installation and Setup

Prerequisites

* Python 3.11 or later
* Ollama
* Git

Step 1: Clone the repository

git clone https://github.com/harshithh-j/adaptive-mas-debugger.git
cd adaptive-mas-debugger

Step 2: Create a virtual environment

python3 -m venv .venv
source .venv/bin/activate

Step 3: Install dependencies

pip install -r requirements.txt

Step 4: Configure Ollama

Install Ollama and download the model:

ollama pull qwen2.5-coder:7b

Ensure the Ollama service is running before starting the application.

Step 5: Start the backend

uvicorn api.main:app --reload

The FastAPI documentation is available at:

http://127.0.0.1:8000/docs

Step 6: Run the frontend

Open frontend/index.html using VS Code Live Server.

⸻

6. Semester 1: Initial Implementation

The first semester focused on developing the initial adaptive multi-agent debugging system.

Implemented Features

* AST-based code complexity analysis.
* Specialised debugging components.
* Adaptive routing mechanism.
* LangGraph-based workflow orchestration.
* Local LLM integration.
* Execution-based code verification.
* Initial retry and correction mechanism.
* Web-based user interface.

Initial Evaluation Results

The initial evaluation consisted of eight debugging cases across three configurations, resulting in 24 experimental runs.

Metric	Single-Agent	Fixed Multi-Agent	Adaptive Multi-Agent
Successful Cases	7/8	7/8	7/8
Success Rate	87.5%	87.5%	87.5%
LLM Calls	18	42	27
LLM Execution Time (s)	467.721	1370.0914	617.8332
Corrections	2	2	2

The initial results showed that adaptive collaboration reduced LLM calls and measured execution time compared with fixed multi-agent execution while maintaining the same observed success rate.

⸻

7. Semester 2: Phase 1

The first phase of the second semester focused on analysing, stabilising, and improving the existing implementation.

7.1 Workflow Improvements

* Improved verification handling.
* Added explicit handling for unavailable verification.
* Improved retry and escalation routing.
* Updated debugging prompts to incorporate previous execution results.
* Added tracking of actual workflow component executions.

7.2 API Improvements

* Improved request validation using Pydantic.
* Added validation for non-empty test cases.
* Improved response structure.
* Integrated the debugging workflow with FastAPI.

7.3 Evaluation Improvements

* Updated the evaluation runner.
* Added execution-history tracking.
* Improved component activation metrics.
* Added separate storage for Semester 2 experimental results.
* Developed an automated report generation script.

7.4 Testing

The updated implementation was tested using Pytest.

Recorded test result: 34 tests passed.

⸻

8. Semester 2: Baseline Evaluation

The Semester 2 baseline evaluation consisted of eight debugging cases executed under three configurations, resulting in 24 experimental runs.

8.1 Experimental Results

Metric	Single-Agent	Fixed Multi-Agent	Adaptive Multi-Agent
Successful Cases	8/8	8/8	8/8
Success Rate	100%	100%	100%
Test Pass Rate	100%	100%	100%
Total LLM Calls	16	40	24
Average LLM Calls	2	5	3
Total LLM Time (s)	441.3949	1902.5818	602.1006
Average LLM Time (s)	55.1744	237.8227	75.2626
Average Component Activations	2	5	3
Corrections	0	0	0

8.2 Observations

1. All three configurations achieved 100% observed success across the eight baseline cases.
2. Fixed multi-agent execution used the highest number of LLM calls and recorded the highest LLM execution time.
3. Adaptive execution reduced LLM calls by 40% compared with fixed multi-agent execution.
4. Adaptive execution reduced measured LLM time by approximately 68.35% compared with fixed multi-agent execution.
5. Adaptive execution used more resources than single-agent execution.

8.3 Adaptive Routing Observation

All eight baseline cases were routed through single-agent execution.

The highest observed escalation score was 0.30, which was below the configured limited-collaboration threshold of 0.35.

Therefore, this baseline does not yet demonstrate the effectiveness of escalation to limited or full collaboration.

The results indicate the need for further investigation into routing calibration and more challenging evaluation cases.

8.4 Experimental Limitations

* The evaluation dataset currently contains only eight cases.
* The baseline did not trigger limited or full collaboration.
* The routing weights and thresholds are manually configured.
* A successful test execution does not necessarily establish that the generated correction identifies the true root cause.
* Larger and more diverse datasets are required for stronger conclusions.

⸻

9. Evaluation Commands

Run the evaluation

PYTHONPATH=. python -m evaluation.run_experiment

Generate report assets

PYTHONPATH=. python -m evaluation.generate_report_assets

Run the test suite

PYTHONPATH=. python -m pytest -v

Generated Evaluation Reports

Semester 2 evaluation outputs are stored separately from the Semester 1 results.

results/
└── semester_2/
    ├── evaluation_results_<timestamp>.json
    └── report_assets/
        ├── per_case_results.csv
        ├── summary_results.csv
        ├── adaptive_routing_results.csv
        └── figures/
            ├── success_rate.png
            ├── llm_calls.png
            ├── llm_time.png
            ├── routing_distribution.png
            ├── escalation_scores.png
            └── component_activations.png

Historical Semester 1 results are preserved in results/semester_1_backup/.

⸻

10. Future Work: Semester 2

The remaining development will focus on improving the adaptive reasoning mechanism and evaluating its effectiveness.

Planned improvements include:

* Enhancing adaptive routing and threshold calibration.
* Improving complexity and uncertainty estimation.
* Strengthening root-cause identification.
* Improving self-correction and verification.
* Expanding the debugging evaluation dataset.
* Comparing single-agent, fixed multi-agent, and adaptive multi-agent configurations.
* Analysing debugging reliability, computational overhead, and collaboration efficiency.

The final objective is to evaluate whether dynamic agent collaboration provides a practical balance between debugging reliability and computational cost.

⸻

11. Research Focus

The project investigates the following research question:

Can adaptive agent collaboration maintain debugging reliability while reducing the computational overhead of fixed multi-agent systems?

The evaluation focuses on:

* Debugging success rate.
* Test pass rate.
* LLM call count.
* LLM execution time.
* Component activation count.
* Adaptive routing behaviour.
* Self-correction performance.