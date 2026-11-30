const debugButton = document.getElementById("debugButton");

debugButton.addEventListener("click", async () => {

    const problem = document.getElementById("problem").value.trim();
    const code = document.getElementById("code").value.trim();

    if (!problem || !code) {
        alert("Please enter both the problem description and code.");
        return;
    }

    debugButton.disabled = true;
    debugButton.textContent = "Debugging...";

    document.getElementById("solution").textContent =
        "Running adaptive debugging workflow...";

    try {

        const response = await fetch("http://127.0.0.1:8000/debug", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                problem: problem,
                code: code
            })
        });

        if (!response.ok) {
            throw new Error(`Server returned ${response.status}`);
        }

        const data = await response.json();

        updateDashboard(data);

    } catch (error) {

        console.error(error);

        document.getElementById("solution").textContent =
            "Error while running the debugging pipeline:\n\n" +
            error.message;

    } finally {

        debugButton.disabled = false;
        debugButton.textContent = "Debug Code";
    }
});


function updateDashboard(data) {

    // Adaptive analysis
    document.getElementById("complexity").textContent =
        formatScore(data.complexity);

    document.getElementById("uncertainty").textContent =
        formatScore(data.uncertainty);

    document.getElementById("ambiguity").textContent =
        formatScore(data.ambiguity);

    document.getElementById("confidence").textContent =
        formatScore(data.confidence);


    // Adaptive routing
    document.getElementById("escalationScore").textContent =
        formatScore(data.escalation_score);

    document.getElementById("collaborationLevel").textContent =
        data.collaboration_level;


    // Final solution
    document.getElementById("solution").textContent =
        data.solution || "No solution returned.";


    // Verification
    document.getElementById("executionStatus").textContent =
        data.execution_status || "—";

    document.getElementById("correctionAttempts").textContent =
        data.correction_attempts ?? "—";


    // LLM metrics
    if (data.metrics) {

        document.getElementById("llmCalls").textContent =
            data.metrics.llm_calls;

        document.getElementById("llmTime").textContent =
            `${data.metrics.llm_time_seconds}s`;
    }


    updateAgentPipeline(data);
}


function updateAgentPipeline(data) {

    const pipeline = document.getElementById("agentPipeline");

    let agents = [
        "Code Analyst",
        "Adaptive Router"
    ];


    if (data.collaboration_level === "single") {

        agents.push("Debugger");

    } else if (data.collaboration_level === "limited") {

        agents.push("Bug Finder");
        agents.push("Debugger");

    } else {

        agents.push("Bug Finder");
        agents.push("Specialist");
        agents.push("Debugger");
    }


    agents.push("Verifier");


    pipeline.innerHTML = agents
        .map((agent, index) => {

            const arrow =
                index < agents.length - 1
                    ? `<div class="arrow">↓</div>`
                    : "";

            return `
                <div class="agent">
                    <span class="status">●</span>
                    ${agent}
                </div>
                ${arrow}
            `;
        })
        .join("");
}


function formatScore(value) {

    if (value === undefined || value === null) {
        return "—";
    }

    return Number(value).toFixed(4);
}