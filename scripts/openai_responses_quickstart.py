"""Minimal Responses API example for local testing.

Requirements:
- Export OPENAI_API_KEY before running (optionally OPENAI_PROJECT/OPENAI_ORG_ID).
- Install `openai>=1.0.0` in the active virtualenv.
"""

from openai import OpenAI


def main() -> None:
    client = OpenAI()  # pulls API key and optional project/org from env
    prompt = "Prompt Orchestrator test message"

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=[
            {
                "role": "user",
                "content": [{"type": "input_text", "text": prompt}],
            }
        ],
    )

    text = response.output[0].content[0].text
    print("MODEL:", response.model)
    print("RESPONSE:\n", text)


if __name__ == "__main__":
    main()
