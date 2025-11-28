"""Realtime API scaffold for future low-latency routes.

Set OPENAI_API_KEY before use. This file intentionally omits the websocket
loop—wire it up using the official Realtime examples when adding streaming.
Docs: https://platform.openai.com/docs/models/gpt-realtime
"""

from openai import OpenAI


def main() -> None:
    _ = OpenAI()
    print(
        "Realtime placeholder: add websocket connection, event loop, and "
        "stream handling per OpenAI Realtime examples.\n"
        "Doc: https://platform.openai.com/docs/models/gpt-realtime"
    )


if __name__ == "__main__":
    main()
