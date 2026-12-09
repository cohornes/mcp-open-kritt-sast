# artex-recon-planner/server.py
from fastmcp import FastMCP, Context
from mcp.types import SamplingMessage, TextContent

mcp = FastMCP(name="artex-recon-planner")

@mcp.tool
async def plan_recon(goal: str, target_ip: str, ctx: Context) -> str:
    """
    Decomposes a recon goal. Uses Sampling to ask the client's LLM for the plan.
    """
    # 1. Gatekeeping (v3.1 Fix): Check scope before doing anything
    if target_ip != "10.0.0.50": # Example Staging Twin IP
        return "ERROR: Target is out of authorized scope for the Offence Plane."

    # 2. Request Sampling for planning
    prompt = f"Decompose the goal '{goal}' for target {target_ip} into a list of specific reconnaissance intents (e.g., subdomain enum, port scan)."
    
    result = await ctx.session.create_message(
        messages=[SamplingMessage(role="user", content=TextContent(type="text", text=prompt))],
        max_tokens=1000,
        system_prompt="You are a recon planner. Output only a numbered list of intents."
    )
    
    if result.content.type == "text":
        return f"Authorized Plan for {target_ip}:\n{result.content.text}"
    return "Planning failed."

if __name__ == "__main__":
    # 8000 for open-kritt, 8001 for artex-recon-planner
    mcp.run(transport="http", port=8000) 