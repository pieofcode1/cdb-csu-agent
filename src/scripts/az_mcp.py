""" Azure MCP Client using Azure OpenAI"""
import asyncio
import os
import logging
import json
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
import logging
import asyncio
from openai import AsyncAzureOpenAI, AzureOpenAI
from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client


load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def main():
    
    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(),
        "https://cognitiveservices.azure.com/.default"
    )

    client = AsyncAzureOpenAI(
        api_version=os.environ["AZURE_AI_API_VERSION"],
        azure_endpoint=os.environ["AI_FOUNDRY_OPENAI_ENDPOINT"],
        # api_key=os.environ["OPENAI_API_KEY"],
        # azure_deployment=os.environ["GPT_MODEL_DEPLOYMENT_NAME"],
        azure_ad_token_provider=token_provider
        # azure_ad_token=DefaultAzureCredential().get_token("https://cognitiveservices.azure.com/.default").token
    )

    # MCP Client configuration
    server_params = StdioServerParameters(
        command="npx",
        args=["-y", "@azure/mcp@latest", "server", "start"],
        env=None,
        log_level=logging.INFO
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # list available tools
            tools = await session.list_tools()
            for tool in tools:
                if tool[0] == "tools":
                    tool_defs = tool[1]
                    print(f"Available Tools: {tool_defs}")

            # MCP tool definition for Azure OpenAI
            available_tools = [{
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.inputSchema
                }
            } for tool in tool_defs]

            # Start the conversation
            messages = []

            while True:
                try:
                    user_input = input("User > ")
                    messages.append({"role": "user", "content": user_input})
                    # First API call to get the assistant's response
                    response = await client.chat.completions.create(
                        model=os.environ["O3_MODEL_DEPLOYMENT_NAME"],
                        messages=messages,
                        tools=available_tools
                    )

                    # Process the response
                    response_message = response.choices[0].message
                    messages.append({"role": response_message.role, "content": response_message.content})
                    print(f"Assistant > {response_message.content}")

                    # Check if the response includes a tool call
                    if response_message.tool_calls:
                        tool_call = response_message.tool_calls[0]
                        tool_name = tool_call.function.name
                        tool_args = json.loads(tool_call.function.arguments)
                        
                        tool_result = await session.call_tool(tool_name, tool_args)
                        print(f"Tool '{tool_name}' executed with result: {tool_result}")

                        # Add the tool result to the conversation
                        messages.append({
                                    "tool_call_id": tool_call.id,
                                    "role": "tool",
                                    "name": tool_call.function.name,
                                    "content": tool_result.content,
                                })
                    else:
                        logger.info("No tool calls were made by the model")

                    # Get the final response from the model
                    final_response = await client.chat.completions.create(
                        model=os.environ["O3_MODEL_DEPLOYMENT_NAME"],
                        messages=messages,
                        tools=available_tools
                    )
                    for item in final_response.choices:
                        print(f"Assistant > {item.message.content}")
                        messages.append({"role": item.message.role, "content": item.message.content})
                
                except Exception as e:
                    logger.error(f"An error occurred: {e}")
                    break


if __name__ == "__main__":
    asyncio.run(main())
