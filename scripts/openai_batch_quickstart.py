"""Minimal Batch API scaffold.

Writes a sample JSONL file and leaves API calls to the official examples.
Set OPENAI_API_KEY before use (and optional OPENAI_PROJECT/OPENAI_ORG_ID).
"""

import json
from pathlib import Path

from openai import OpenAI

BATCH_FILE = Path("batch_input.jsonl")


def write_sample_batch() -> None:
    """Create a small JSONL batch file for Responses API calls."""
    records = [
        {
            "custom_id": "job-1",
            "method": "POST",
            "url": "/v1/responses",
            "body": {
                "model": "gpt-4.1-mini",
                "input": [
                    {
                        "role": "user",
                        "content": [{"type": "input_text", "text": "Sample batch prompt 1"}],
                    }
                ],
            },
        },
        {
            "custom_id": "job-2",
            "method": "POST",
            "url": "/v1/responses",
            "body": {
                "model": "gpt-4.1-mini",
                "input": [
                    {
                        "role": "user",
                        "content": [{"type": "input_text", "text": "Sample batch prompt 2"}],
                    }
                ],
            },
        },
    ]
    with BATCH_FILE.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record) + "\n")
    print(f"Wrote batch file: {BATCH_FILE.resolve()}")
    print("Use this file with the OpenAI Batch API (create/status/cancel per docs).")


def main() -> None:
    # Instantiate to validate env wiring; actual batch create calls are left to the docs.
    _ = OpenAI()
    write_sample_batch()
    print(
        "\nNext: pair this JSONL with the official Batch API create/status examples "
        "to run end-to-end."
    )


if __name__ == "__main__":
    main()
