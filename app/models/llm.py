import time
import ollama

MODEL_NAME = "qwen2.5-coder:7b-instruct"

llm_call_count = 0
total_llm_time = 0.0


def generate_response(prompt: str) -> str:
    global llm_call_count, total_llm_time

    start_time = time.perf_counter()

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    elapsed = time.perf_counter() - start_time

    llm_call_count += 1
    total_llm_time += elapsed

    return response["message"]["content"]

def reset_llm_metrics():
    global llm_call_count, total_llm_time

    llm_call_count = 0
    total_llm_time = 0.0

def get_llm_metrics() -> dict:
    return {
        "llm_calls": llm_call_count,
        "llm_time_seconds": round(total_llm_time, 4),
    }