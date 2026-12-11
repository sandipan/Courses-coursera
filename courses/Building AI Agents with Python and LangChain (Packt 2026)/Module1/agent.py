import os
from dotenv import load_dotenv
from litellm import completion

load_dotenv()

def ask_model(prompt, provider="gemini"):
    if provider == "gemini":
        #model = "gemini/gemini-2.5-flash"
        model = "gemini/gemini-3.5-flash-lite"
        api_key = os.getenv("GEMINI_API_KEY")

    elif provider == "ollama":
        model = "ollama_chat/qwen3.5:4b"
        api_key = "ollama"

    response = completion(
        model=model,
        api_key=api_key,
        messages=[
            {"role": "user", "content": prompt}
        ],
        **(
            {"api_base": "http://localhost:11434"}
            if provider == "ollama" else {}
        )
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    provider = input("Choose model (gemini/ollama): ").strip()

    while True:
        prompt = input("\nYou: ")

        if prompt.lower() in ["exit", "quit"]:
            break

        try:
            answer = ask_model(prompt, provider)
            print("\nAssistant:", answer)

        except Exception as e:
            print("\nError:", e)
