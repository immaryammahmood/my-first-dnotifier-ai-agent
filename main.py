"""Connect to DNotifier and run your first AI agent.

The agent has one tool, math.add, and the model decides when to call it.

Usage:
    python3 main.py
    python3 main.py "What is 1250 + 4375?"
"""
import asyncio
import sys

from dnotifier import define_agent

from config import create_client


async def add_numbers(args, context):
    # A tool is a function in your own code that the agent may call.
    return {"sum": args["a"] + args["b"]}


async def main() -> int:
    question = " ".join(sys.argv[1:]) or "What is 21 + 21?"
    notifier = create_client()
    try:
        # 1. Connect with your project's keys.
        try:
            await notifier.connect()
        except Exception as error:
            print(f"Could not connect: {error}", file=sys.stderr)
            print(
                "Check DNOTIFIER_APP_ID and DNOTIFIER_SECRET in your .env file, and your internet connection.",
                file=sys.stderr,
            )
            return 1
        print("Connected to DNotifier.")

        if not notifier.ai_enabled:
            print(
                "AI features are not enabled on this project. "
                "Agents need a paid plan: https://www.dnotifier.com/pricing/",
                file=sys.stderr,
            )
            return 1

        # 2. Give the agent a tool from your own code.
        add = notifier.tools.register({
            "name": "math.add",
            "description": "Add two numbers",
            "inputSchema": {
                "type": "object",
                "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
                "required": ["a", "b"],
            },
            "execute": add_numbers,
        })

        # 3. An agent is instructions, a model and the tools it may use.
        agent = define_agent(
            name="calculator",
            instructions="You are a calculator. Use math.add to add numbers.",
            provider="open_ai",
            model="gpt-4o-mini",
            tools=[add],
            permissions={"math.add": ["execute"]},
            observability=False,  # shows the run in the portal under Observe > Traces
        )

        # 4. Run it.
        print(f"You: {question}")
        result = await notifier.run_agent(agent, input=question)
        print(f"Agent: {result['output']}")
        print("See this run at https://app.dnotifier.com under Observe > Traces.")
        return 0
    except Exception as error:
        print(f"The agent run failed: {error}", file=sys.stderr)
        return 1
    finally:
        await notifier.disconnect()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
