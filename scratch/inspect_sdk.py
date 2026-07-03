import asyncio
import google.antigravity as agy
from dotenv import load_dotenv

load_dotenv()

async def test_quota_reset():
    config = agy.LocalAgentConfig(
        model="gemini-3.5-flash",
        capabilities=agy.types.CapabilitiesConfig(
            enabled_tools=[agy.types.BuiltinTools.ASK_QUESTION]
        )
    )
    try:
        async with agy.Agent(config=config) as agent:
            resp = await agent.chat("Hi")
            text = await resp.text()
            print("SUCCESS: Quota has reset!")
            print(f"Response: '{text}'")
    except Exception as e:
        print(f"FAILED: Quota has NOT reset yet. Error: {e}")

asyncio.run(test_quota_reset())
