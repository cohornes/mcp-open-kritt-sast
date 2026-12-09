# open-kritt-sast/server.py
from fastmcp import FastMCP, Context
from mcp.types import SamplingMessage, TextContent

mcp = FastMCP(name="open-kritt-sast")

@mcp.tool
async def scan_and_prioritize(repo_url: str, branch: str, ctx: Context) -> str:
    """
    Scans a repository and uses the client's LLM (via Sampling)
    to prioritize the findings for the staging twin.
    """
    # 1. Logic to trigger open-kritt scan (mocked here)
    raw_findings = f"Found: CWE-79 XSS in login.js, CWE-89 SQLi in user.py for {repo_url}"

    # 2. Request Sampling from the Client
    prompt = f"Given these raw code findings: '{raw_findings}', which one is the highest priority to test first on our staging twin, and why?"
    
    result = await ctx.session.create_message(
        messages=[SamplingMessage(role="user", content=TextContent(type="text", text=prompt))],
        max_tokens=500,
        system_prompt="You are an expert security researcher prioritizing vulnerabilities for active testing."
    )
    
    # 3. Return the LLM's decision to the client
    if result.content.type == "text":
        return f"Priority Analysis: {result.content.text}"
    return "Scan completed, but LLM analysis failed."


if __name__ == "__main__":
    # 8000 for open-kritt, 8001 for artex-recon-planner
    mcp.run(transport="http", port=8000) 