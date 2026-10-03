"""Manual Gemini connection smoke test; importing this file makes no API call."""


def main() -> None:
    """Use the existing client and model to request a brief greeting."""
    if __package__:
        from .gemini_client import client
    else:
        from gemini_client import client

    interaction = client.interactions.create(
        model="gemini-3.8-flash",
        input="Say hello to the Melbourne 2050 project in one sentence.",
        timeout=60,
    )
    print(interaction.output_text)


if __name__ == "__main__":
    main()
