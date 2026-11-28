
import requests
import time

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:3b"


def ask_llm(prompt):
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False
    }

    try:
        start_time = time.time()

        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=300
        )

        response.raise_for_status()
        result = response.json()

        elapsed = time.time() - start_time

        print("\nMODEL:", result.get("model"))
        print("\nAI RESPONSE:\n")
        print(result.get("response"))

        print("\n--- PERFORMANCE ---")
        print("Elapsed time:", round(elapsed, 2), "seconds")
        print("Prompt tokens:", result.get("prompt_eval_count"))
        print("Generated tokens:", result.get("eval_count"))

        eval_duration = result.get("eval_duration", 0)

        if eval_duration:
            speed = result.get("eval_count", 0) / (
                eval_duration / 1_000_000_000
            )
            print("Generation speed:", round(speed, 2), "tokens/sec")

    except requests.exceptions.RequestException as error:
        print("Ollama API error:", error)


if __name__ == "__main__":
    prompt = input("Enter your question: ")
    ask_llm(prompt)
