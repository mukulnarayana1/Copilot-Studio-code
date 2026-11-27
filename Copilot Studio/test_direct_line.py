
import asyncio

from direct_line import DirectLineClient


async def main():

    client = DirectLineClient()

    print("=" * 60)
    print("CareSource Agent - Interactive Chat")
    print("=" * 60)

    try:
        # Start one conversation
        print("\nConnecting to CareSource agent...")

        session = await client.start_conversation()

        print("[CONNECTED] Conversation started successfully.")
        print("You can now chat with your CareSource agent.")
        print("Type 'exit' or 'quit' to end the conversation.")
        print("-" * 60)

        # Continuous conversation loop
        while True:

            user_message = input("\nYou: ").strip()

            if not user_message:
                continue

            if user_message.lower() in ["exit", "quit"]:
                print("\nChat ended.")
                break

            try:
                # Send user message
                await client.send_message(
                    session,
                    user_message,
                )

                # Wait for agent response
                print("\nCareSource: ", end="", flush=True)

                reply, watermark = await client.get_response(
                    session,
                    timeout=60.0,
                    interval=1.0,
                )

                print(reply)

            except Exception as error:
                print(f"\n[ERROR] {error}")

    except Exception as error:
        print(f"\n[CONNECTION ERROR] {error}")


if __name__ == "__main__":
    asyncio.run(main())
