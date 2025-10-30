""" Profiler agent related functionality """

import json
import os
from openai import AsyncAzureOpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from pydantic import BaseModel, Field
from agents import (
    OpenAIChatCompletionsModel,
    set_default_openai_client,
    set_default_openai_api,
    set_tracing_disabled,
    Agent, GuardrailFunctionOutput, Runner,
    input_guardrail,
    output_guardrail,
    function_tool,
    InputGuardrailTripwireTriggered,
    RunContextWrapper,
    AgentOutputSchema
)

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
from src.core.utils import prompts
from src.core.agents.oai.tools_def import *


###############################################################################
# 0) Initialze OpenAI Client
###############################################################################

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

set_default_openai_client(client)
set_default_openai_api("chat_completions")
# set_default_openai_api("responses")
set_tracing_disabled(disabled=True)


###############################################################################
# 1) Guardrail Agent
###############################################################################

safety_check_agent: Agent = Agent(
    name="Safety Check Agent",
    instructions=prompts.SAFETY_CHECK_PROMPT,
    output_type=AgentOutputSchema(SafetyCheck, strict_json_schema=False),
    model=OpenAIChatCompletionsModel(
        model = os.environ["GPT_MODEL_DEPLOYMENT_NAME"],
        openai_client= client
    )
)

async def safety_guardrail(
    ctx: RunContextWrapper, agent: Agent, input_data: str
) -> GuardrailFunctionOutput:
    """Check for safe and allowed input"""
    result = await Runner.run(agent, input_data, context=ctx.context)
    output = result.final_output_as(SafetyCheck)

    return GuardrailFunctionOutput(
        output_info=output.reasoning,
        tripwire_triggered=not output.is_safe_and_relevant
    )

###############################################################################
# 2) Profile Collector Agent (Conversational)
###############################################################################

profile_collector_agent = Agent(
    name="Profile Collector Agent",
    instructions=prompts.PROFILE_COLLECTION_PROMPT,
    # input_guardrails=[input_guardrail(safety_guardrail)],
    model=OpenAIChatCompletionsModel(
        model = os.environ["GPT_MODEL_DEPLOYMENT_NAME"],
        openai_client= client
    )
)



###############################################################################
# 3) Profile Extractor Agent
###############################################################################

profile_extractor_agent = Agent(
    name="Profile Extractor Agent",
    instructions=prompts.PROFILE_EXTRACTOR_PROMPT,
    output_type=AgentOutputSchema(CosmosDBAnalysisProfile, strict_json_schema=False),
    model=OpenAIChatCompletionsModel(
        model = os.environ["GPT_MODEL_DEPLOYMENT_NAME"],
        openai_client= client
    )
)


###############################################################################
# 4) Reporting Agent
###############################################################################

reporting_agent = Agent(
    name="CosmosDB Resource Reporting Agent",
    instructions=prompts.REPORTING_AGENT_PROMPT,
    input_guardrails=[input_guardrail(safety_guardrail)],
    output_type=AgentOutputSchema(AnalysisReport, strict_json_schema=False),
    model=OpenAIChatCompletionsModel(
        model = os.environ["GPT_MODEL_DEPLOYMENT_NAME"],
        openai_client= client
    )
)


###############################################################################
# 5) Planner Agent
###############################################################################

planner_agent = Agent(
    name="Planning Agent",
    instructions=prompts.PLANNING_AGENT_PROMPT,
    output_type=AgentOutputSchema(CosmosDBAccountInfo, strict_json_schema=False),
    handoffs=[reporting_agent],
    tools=[get_all_cosmosdb_accounts],
    model=OpenAIChatCompletionsModel(
        model = os.environ["GPT_MODEL_DEPLOYMENT_NAME"],
        openai_client= client
    )
)
