""" Profiler agent related functionality """

import json
import os
import logging
from openai import AsyncAzureOpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from pydantic import BaseModel, Field

from azure.identity.aio import AzureCliCredential
from semantic_kernel import Kernel
from semantic_kernel.agents import ChatCompletionAgent, ChatHistoryAgentThread
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion, AzureChatPromptExecutionSettings
from semantic_kernel.functions.kernel_arguments import KernelArguments
from semantic_kernel.contents.chat_history import ChatHistory
from semantic_kernel.utils.logging import setup_logging
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

from src.core.schema.cdb_models import (
    CosmosDBAnalysisProfile,
    CosmosDBAccount,
    CosmosDBAccountInfo,
    AnalysisReport,
    CosmosDBAccountMetricDefinition,
    CosmosDBAccountMetricValue,
    CosmosDBAccountUsage
)

from src.core.utils import prompts
from src.core.agents.sk.tools_def import *


service_id = "default"

setup_logging()
# Set the logging level for  semantic_kernel.kernel to DEBUG.
logging.basicConfig(
    format="[%(asctime)s - %(name)s:%(lineno)d - %(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("kernel")
logger.setLevel(logging.DEBUG)


token_provider = get_bearer_token_provider(
    DefaultAzureCredential(), 
    "https://cognitiveservices.azure.com/.default"
)


###############################################################################
# 1) Profile Collector Agent (Conversational)
###############################################################################

def create_profile_collector_agent() -> ChatCompletionAgent:
    """Create and return the profile collector agent."""
    # 1. Create the prompt settings
    settings = AzureChatPromptExecutionSettings()
    # settings.response_format = CosmosDBAnalysisProfile

    # 2. Create the agent by specifying the service
    agent = ChatCompletionAgent(
        service=AzureChatCompletion(
            # credential=AzureCliCredential(),
            endpoint=os.environ["AI_FOUNDRY_OPENAI_ENDPOINT"],
            deployment_name=os.environ["GPT_MODEL_DEPLOYMENT_NAME"],
            ad_token_provider=token_provider,
        ),
        name="CDBProfileCollectorAgent",
        instructions=prompts.PROFILE_COLLECTION_PROMPT,
        arguments=KernelArguments(settings=settings),
    )

    return agent


profile_collector_agent = create_profile_collector_agent()

###############################################################################
# 2) Profile Extractor Agent
###############################################################################
def create_profile_extraction_agent() -> ChatCompletionAgent:
    """ Create and return profile extraction agent """
    # 1. Create the prompt settings
    settings = AzureChatPromptExecutionSettings()
    settings.response_format = CosmosDBAnalysisProfile

    # 2. Create the agent by specifying the service
    agent = ChatCompletionAgent(
        service=AzureChatCompletion(
            # credential=AzureCliCredential(),
            endpoint=os.environ["AI_FOUNDRY_OPENAI_ENDPOINT"],
            deployment_name=os.environ["GPT_MODEL_DEPLOYMENT_NAME"],
            ad_token_provider=token_provider,
        ),
        name="CDBProfileExtractionAgent",
        instructions=prompts.PROFILE_EXTRACTOR_PROMPT,
        arguments=KernelArguments(settings=settings),
    )

    return agent

profile_extraction_agent = create_profile_extraction_agent()



###############################################################################
# 3) Planning Agent
###############################################################################

def create_planning_agent() -> ChatCompletionAgent:
    """Create and return the planning agent."""
    # 1. Create the prompt settings
    settings = AzureChatPromptExecutionSettings()
    # settings.response_format = CosmosDBAccountInfo

    # 2. Create the agent by specifying the service
    agent = ChatCompletionAgent(
        service=AzureChatCompletion(
            # credential=AzureCliCredential(),
            endpoint=os.environ["AI_FOUNDRY_OPENAI_ENDPOINT"],
            deployment_name=os.environ["GPT_MODEL_DEPLOYMENT_NAME"],
            ad_token_provider=token_provider,
        ),
        name="CDBPlanningAgent",
        instructions=prompts.PLANNING_AGENT_PROMPT2,
        arguments=KernelArguments(settings=settings),
        plugins=[CDBToolsPlugin()],
    )

    return agent

planning_agent = create_planning_agent()

###############################################################################
# 4) Reporting Agent
###############################################################################

def create_reporting_agent() -> ChatCompletionAgent:
    """Create and return the reporting agent."""
    # 1. Create the prompt settings
    settings = AzureChatPromptExecutionSettings()
    settings.response_format = AnalysisReport

    # 2. Create the agent by specifying the service
    agent = ChatCompletionAgent(
        service=AzureChatCompletion(
            # credential=AzureCliCredential(),
            endpoint=os.environ["AI_FOUNDRY_OPENAI_ENDPOINT"],
            deployment_name=os.environ["GPT_MODEL_DEPLOYMENT_NAME"],
            ad_token_provider=token_provider,
        ),
        name="CDBReportingAgent",
        instructions=prompts.REPORTING_AGENT_PROMPT,
        arguments=KernelArguments(settings=settings),
    )

    return agent

reporting_agent = create_reporting_agent()