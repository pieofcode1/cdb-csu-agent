import asyncio
import os
import logging
import json
from IPython.display import Markdown, display
from pprint import pprint
from dotenv import load_dotenv
from azure.identity.aio import AzureCliCredential
from semantic_kernel.utils.logging import setup_logging
from semantic_kernel import Kernel
from semantic_kernel.agents import (
    Agent, ChatCompletionAgent, ChatHistoryAgentThread, HandoffOrchestration, 
    OrchestrationHandoffs, SequentialOrchestration
)
from semantic_kernel.agents.runtime import InProcessRuntime
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion, AzureChatPromptExecutionSettings
from semantic_kernel.functions.kernel_arguments import KernelArguments
from semantic_kernel.contents.chat_history import ChatHistory
from semantic_kernel.utils.logging import setup_logging
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from semantic_kernel.agents.runtime import InProcessRuntime
from semantic_kernel.contents import AuthorRole, ChatMessageContent, FunctionCallContent, FunctionResultContent

# Load environment variables from .env file
load_dotenv()
# print("Environment variables loaded.", os.environ)

service_id = "default"

setup_logging()
# Set the logging level for  semantic_kernel.kernel to DEBUG.
logging.basicConfig(
    format="[%(asctime)s - %(name)s:%(lineno)d - %(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("kernel")
logger.setLevel(logging.DEBUG)

from src.core.schema.cdb_models import (
    CosmosDBAnalysisProfile,
    CosmosDBAccount,
    CosmosDBAccountInfo,
    AnalysisReport,
    CosmosDBAccountMetricDefinition,
    CosmosDBAccountMetricValue,
    CosmosDBAccountUsage
)
from src.core.schema.common import SafetyCheck
import src.core.utils.prompts as prompts
from src.core.agents.sk.tools_def import (
    CDBToolsPlugin
)
import src.core.agents.sk.profiler as tg


def get_agents() -> tuple[list[Agent], OrchestrationHandoffs]:

    # Define the handoff relationships between agents
    handoffs = {
        tg.planning_agent.name: {
            tg.reporting_agent.name: "After retrieving CosmosDB Account data, always hand off to the reporting agent to generate the final report.",
        }
    }
    return [tg.planning_agent, tg.reporting_agent], handoffs


# The default input transform will attempt to serialize an object into a string by using
# `json.dump()`. However, an object of a Pydantic model type cannot be directly serialize
# by `json.dump()`. Thus, we will need a custom transform.
def custom_input_transform(input_message: CosmosDBAccountInfo) -> ChatMessageContent:
    return ChatMessageContent(role=AuthorRole.USER, content=input_message.model_dump_json())


def agent_response_callback(message: ChatMessageContent) -> None:
    """Observer function to print the messages from the agents.

    Please note that this function is called whenever the agent generates a response,
    including the internal processing messages (such as tool calls) that are not visible
    to other agents in the orchestration.
    """
    print(f"{message.name}: {message.content}")
    for item in message.items:
        if isinstance(item, FunctionCallContent):
            print(f"Calling '{item.name}' with arguments '{item.arguments}'")
        if isinstance(item, FunctionResultContent):
            print(f"Result from '{item.name}' is '{item.result}'")


def is_profile_complete(profile: CosmosDBAnalysisProfile) -> bool:
    """ Check if the user profile is complete """

    # Check the pydantic model for completeness
    try:
        if profile.subscription_id.strip() == "":
            print("Profile is missing subscription_id.")
            return False
        if profile.resource_group.strip() == "":
            print("Profile is missing resource_group.")
            return False

    except Exception as e:
        print(f"Error checking profile completeness: {e}")
        return False

    return True


async def analyse_cdb_profile(profile: CosmosDBAnalysisProfile):
    """Analyze the Cosmos DB profile."""

    prompt = prompts.ANALYSIS_PROMPT.format(subscription_id=profile.subscription_id)
    # 1. Create a handoff orchestration with multiple agents
    #    and a custom input transform.
    # To enable structured input, you must specify the input transform
    #   and the generic types for the orchestration,
    agents, handoffs = get_agents()
    # handoff_orchestration = HandoffOrchestration[CosmosDBAccountInfo, ChatMessageContent](
    #     members=agents,
    #     handoffs=handoffs,
    #     input_transform=custom_input_transform,
    # )
    sequential_orchestration = SequentialOrchestration(
        members=agents,
        agent_response_callback=agent_response_callback,
    )

    # 2. Create a runtime and start it
    runtime = InProcessRuntime()
    runtime.start()

    # 3. Invoke the orchestration with a task and the runtime
    orchestration_result = await sequential_orchestration.invoke(
        task=prompt,
        runtime=runtime,
    )

    # 4. Wait for the results
    plan_results = await orchestration_result.get()
    # print(plan_results)

    # 5. Stop the runtime after the invocation is complete
    await runtime.stop_when_idle()

    return plan_results


async def main():
    """Main function to run the conversational agent for collecting CosmosDB profile information."""
    # 3. Create a thread to hold the conversation
    # If no thread is provided, a new thread will be
    # created and returned with the initial response
    thread: ChatHistoryAgentThread = None
    print("Hey! I am your personalized CosmosDB Analysis Agent.")
    print("Please tell me about the subscription and resource group you want to analyze.")

    final_analysis_results = None
    while True:
        # Get user input
        prompt = input("> ").strip()
        if not prompt:
            continue

        try:
            # Run the conversational profile collector
            # 4. Invoke the agent for a response
            response = await tg.profile_collector_agent.get_response(messages=prompt, thread=thread)
            print(response.name, type(response.content), response.message.content)
            # 4. Store the thread, which allows the agent to
            # maintain conversation history across multiple messages.
            thread = response.thread

        except Exception as e:
            print(f"Exception occurred: {e}")
            print("Please provide the relevant information about your subscription and resource group.")
            continue

        if response.content.content.strip() == "DONE":
            print("Great! I have all the information I need to analyze your CosmosDB profile.")
            print("Now let me analyze the information...")

            print("Thread: ", thread)
            # The conversation is done, now call the extractor agent
             # 4. Invoke the agent for a structured response
            extraction_response = await tg.profile_extraction_agent.get_response(messages=[
                "Extract the analysis profile from the conversation history and return as JSON"
            ], thread=thread)
            # 5. Validate the response and print the structured output
            # print(type(extraction_response), vars(extraction_response))
            cdb_analysis_profile = CosmosDBAnalysisProfile.model_validate(json.loads(extraction_response.message.content))
            print(f"# {extraction_response.name}:\n\n{cdb_analysis_profile.model_dump_json(indent=4)}")
            if is_profile_complete(cdb_analysis_profile):
                print("Profile complete. Proceeding with analysis.")
                plan_results = await analyse_cdb_profile(cdb_analysis_profile)

                # The planner agent hands off directly to the reporting agent
                # The final output of the chain is the markdown report

                # report_md = plan_results.final_output.markdown
                print("Analysis complete.")
                print("Response type:", type(plan_results))
                report = AnalysisReport.model_validate(json.loads(plan_results.content))
                print(report)

                final_analysis_results = report
                break
            else:
                print("Sorry, still missing the necessary information in the conversation. Let's try again.")
                continue
        else:
            print(response.content)

    return final_analysis_results


if __name__ == "__main__":
    final_results = asyncio.run(main())
    print(type(final_results))
    display((final_results.markdown))
