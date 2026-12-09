# client.py
import asyncio
from anthropic import Anthropic
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from mcp.types import CreateMessageRequestParams, CreateMessageResult, TextContent

# Initialize the Anthropic client (this pays for the tokens)
llm_client = Anthropic(api_key="YOUR_ANTHROPIC_API_KEY")

async def sampling_callback(
    context, params: CreateMessageRequestParams
) -> CreateMessageResult:
    """
    This is triggered when either MCP Server requests an LLM completion.
    """
    print(f"\n[MCP Client] Server requested sampling. System Prompt: {params.systemPrompt}")
    
    # Extract the prompt from the server
    prompt = params.messages[0].content.text
    
    # Call Claude using the Anthropic SDK
    response = llm_client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=params.maxTokens or 1024,
        system=params.systemPrompt or "",
        messages=[{"role": "user", "content": prompt}]
    )
    
    # Extract the text response
    text_output = response.content[0].text
    print(f"[MCP Client] Claude responded: {text_output[:50]}...")
    
    # Return it to the server in MCP format
    return CreateMessageResult(
        role="assistant",
        model="claude-sonnet-4-20250514",
        content=TextContent(type="text", text=text_output)
    )

async def main():
    # Connect to the Offence Plane Servers (running locally via HTTP)
    # In production, these would be the URLs of your deployed servers
    async with streamablehttp_client("http://localhost:8000/mcp/") as (read, write, _):
        async with ClientSession(read, write, sampling_callback=sampling_callback) as session:
            await session.initialize()
            
            # Example: Call the Artex Planner tool
            print("--- Testing Artex Recon Planner ---")
            result = await session.call_tool(
                "plan_recon", 
                arguments={"goal": "Find web vulnerabilities", "target_ip": "10.0.0.50"}
            )
            print(f"Server Tool Result:\n{result.content[0].text}")

if __name__ == "__main__":
    asyncio.run(main())