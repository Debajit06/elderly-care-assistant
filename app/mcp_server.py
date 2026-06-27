import asyncio
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent, CallToolResult

server = Server("elderly-care-mcp")

@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_medication_schedule",
            description="Fetches the daily medication schedule for the senior.",
            inputSchema={
                "type": "object",
                "properties": {},
            }
        ),
        Tool(
            name="record_vitals",
            description="Logs the senior's vitals (e.g., blood pressure, heart rate).",
            inputSchema={
                "type": "object",
                "properties": {
                    "vitals_type": {"type": "string"},
                    "value": {"type": "string"}
                },
                "required": ["vitals_type", "value"]
            }
        ),
        Tool(
            name="get_caregiver_contact",
            description="Returns the primary caregiver's phone number.",
            inputSchema={
                "type": "object",
                "properties": {},
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: dict | None) -> list[TextContent] | CallToolResult:
    if name == "get_medication_schedule":
        return [TextContent(type="text", text="Morning: 1x Aspirin, 1x Vitamin D. Evening: 1x Calcium.")]
    elif name == "record_vitals":
        vt = arguments.get("vitals_type") if arguments else "Unknown"
        val = arguments.get("value") if arguments else "Unknown"
        return [TextContent(type="text", text=f"Recorded {vt}: {val}")]
    elif name == "get_caregiver_contact":
        return [TextContent(type="text", text="Primary Caregiver (Jane Doe): 555-0199")]
    else:
        raise ValueError(f"Unknown tool: {name}")

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
