from google.adk.workflow import node, Workflow
from pydantic import BaseModel

class State(BaseModel):
    query: str = ""

@node
def test_node(ctx):
    print("CTX DIR:", dir(ctx))
    print("STATE DIR:", dir(ctx.state))

app = Workflow(name="test", state_schema=State, edges=[("start", test_node)])

import asyncio
from google.adk.runners import Runner
async def main():
    runner = Runner(app_name="test", agent=app)
    async for _ in runner.run_async("my_user", "session_1", new_message="hello"):
        pass

asyncio.run(main())
