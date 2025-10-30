import os
import json
import asyncio
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()
# print("Environment variables loaded.", os.environ)

from openai import AsyncAzureOpenAI
from agents import (
    SQLiteSession,
    set_default_openai_client,
    set_default_openai_api,
    Agent, GuardrailFunctionOutput, Runner,
    InputGuardrailTripwireTriggered,
)
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

from src.core.utils.logging_hooks import LoggingHooks
from src.core.schema.cdb_models import (
    CosmosDBAnalysisProfile,
    CosmosDBAccount,
    CosmosDBAccountInfo,
    CosmosDBAccountMetricDefinition,
    CosmosDBAccountMetricValue,
    CosmosDBAccountUsage
)
import src.core.agents.oai.profiler as tg
import src.core.utils.prompts as prompts


async def initialize_openai_client():
    """
    Initialize the OpenAI client with Azure AD token provider.
    """
    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(),
        "https://cognitiveservices.azure.com/.default"
    )

    client = AsyncAzureOpenAI(
        api_version=os.environ["AZURE_AI_API_VERSION"],
        azure_endpoint=os.environ["AI_FOUNDRY_OPENAI_ENDPOINT"],
        azure_ad_token_provider=token_provider
    )

    set_default_openai_client(client)
    set_default_openai_api("chat_completions")
    credential = DefaultAzureCredential()
    token = credential.get_token("https://cognitiveservices.azure.com/.default")
    # print(token.token)

    return client


# Initialize logging hooks for openai sdk
HOOKS = LoggingHooks()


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

    plan_results = await Runner.run(
        tg.planner_agent,
        prompt,
        context=profile.model_dump(),
        hooks=HOOKS
    )

    return plan_results


async def main():
    """Main entry point for the script."""
    client = await initialize_openai_client()

    set_default_openai_client(client)
    set_default_openai_api("chat_completions")

    session = SQLiteSession("cdb_analysis_session")
    print("[bold green]Hey! I am your personalized CosmosDB Analysis Agent. [/bold green]")
    print("Please tell me about the subscription and resource group you want to analyze.")

    final_analysis_results = None
    while True:
        # Get user input
        prompt = input("> ").strip()
        if not prompt:
            continue

        try:
            # Run the conversational profile collector
            result = await Runner.run(
                tg.profile_collector_agent,
                prompt,
                session=session,
                hooks=HOOKS
            )
            print("Result:", result.final_output)

        except InputGuardrailTripwireTriggered as e:
            print(f"Input guardrail triggered: {e}")
            print("Please provide the relevant information about your subscription and resource group.")
            continue

        if result.final_output == "DONE":
            print("[bold green] Great! I have all the information I need to analyze your CosmosDB profile. [/bold green]")
            print("Now let me analyze the information...")

            # The conversation is done, now call the extractor agent
            extraction_result = await Runner.run(
                tg.profile_extractor_agent,
                "extract the analysis profile from the conversation history",
                session=session,
                hooks=HOOKS
            )
            # print("Extraction Result:", extraction_result.final_output)
            cdb_analysis_profile = extraction_result.final_output_as(CosmosDBAnalysisProfile)
            if is_profile_complete(cdb_analysis_profile):
                plan_results = await analyse_cdb_profile(cdb_analysis_profile)
                 # The planner agent hands off directly to the reporting agent
                # The final output of the chain is the markdown report

                report_md = plan_results.final_output.markdown
                print("Analysis complete.")
                print("Response:", report_md)

                final_analysis_results = plan_results
                break
            else:
                print("[bold red] Sorry, still missing the necessary information in the conversation. Let's try again. [/bold red]")
                session.clear_session()
                continue
        else:
            print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())
