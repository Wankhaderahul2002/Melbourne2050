"""Manual Gemini connection smoke test; importing this file makes no API call."""

import os


def main() -> None:
    """Use the existing client and model to request a brief greeting."""
    if __package__:
        from .gemini_client import client
    else:
        from gemini_client import client

    interaction = client.interactions.create(
        model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
        input="Say hello to the Melbourne 2050 project in one sentence.",
        timeout=60,
    )
    print(interaction.output_text)


if __name__ == "__main__":
    main()
