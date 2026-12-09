# mcp-open-kritt-sast
 Exposes the open-kritt code vulnerability research engine to the AI.

Step 1: Write the MCP Servers (Using Sampling)
We will use fastmcp to build the servers. Note how the tools request a completion via ctx.session.create_message.

Server 1: open-kritt-sast (Code Research)
This server scans code and uses Sampling to let the client's LLM analyze the raw findings and prioritize them for the staging twin.

Server 2: artex-recon-planner (Attack Planning)
This server handles goal decomposition and only allows execution if the target is explicitly authorized. It uses Sampling to let the LLM plan the reconnaissance steps.



Step 2: The Client-Side Sampling Callback
The client is your Defence Plane orchestrator (or your local testing script). It connects to the servers and provides the sampling_callback that actually makes the Anthropic API call.


Step 3: How This Aligns with the v3.1 Fixes
Scope Gate is Enforced: In plan_recon, the server itself checks the target_ip before it even asks the LLM to plan. If it's not the staging twin, it returns an error immediately. The Sampling callback never even gets triggered for illegal targets.

No Stolen API Keys: The Offence Plane servers have zero Anthropic credentials. If a malicious actor compromises the artex-recon-planner server, they cannot run up your LLM bill, nor can they use your API key to generate malicious content. They can only trigger the client (your Defence Plane) to make calls, and your client can reject or audit those calls .

Clean Separation: The server logic is purely about open-kritt / ARTEX orchestration and scope validation. The client logic (Defence Plane) owns the LLM interaction, which means you can log every single LLM call, apply moderation, and track token usage centrally in your Defence Plane.

A Note on FastMCP Versions
The code above uses the standard MCP ctx.session.create_message which is compatible with the current protocol. Be aware that in FastMCP 4, ctx.sample() was removed, but you can still use the InputRequiredResult pattern or stay on FastMCP 3.x if you prefer the direct ctx.session.create_message syntax . For an MSc thesis project, the create_message approach is clean and directly demonstrates the Sampling concept you are writing about.