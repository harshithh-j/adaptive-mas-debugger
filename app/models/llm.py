import ollama


MODEL_NAME = "qwen2.5-coder:7b-instruct"


def generate_response(prompt: str) -> str:
    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    return response["message"]["content"]