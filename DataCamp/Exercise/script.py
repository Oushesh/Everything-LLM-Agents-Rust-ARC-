@mcp.tool()
async def summarize(text_to_summarize: str, ctx: Context):
    prompt = f"Please summarize the following text:\n{text_to_summarize}"

    # Ask the client's model to summarize, steered by a system prompt
    result = await ctx.session.create_message(
        messages=[
            SamplingMessage(role="user", content=TextContent(type="text", text=prompt))
        ],
        system_prompt="You are an summarizer agent whose job is to concisely and accurately summarize text",
        max_tokens=1000,
    )

    # Return the generated text
    return result.content.text


# Run the tool through a real MCP client-server session
summary = run_tool("lots of text")
print(summary)


"""
How to build agents where MCP will summarise them for you.

"""