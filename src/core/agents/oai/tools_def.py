""" Tools definition for OAI Agents SDK """
from typing import List
from agents import (
    function_tool
)
from src.core.schema.cdb_models import (
    CosmosDBAccount
)
import src.core.tools.cdb_tools as tools


@function_tool
def get_all_cosmosdb_accounts() -> List[CosmosDBAccount]:
    """
    Get all CosmosDB database accounts for a subscription id set in the environment variable.
    Returns:
        List[CosmosDBAccount]: A list of CosmosDB database accounts in the specified subscription.
    """
    return tools.get_all_cosmosdb_accounts()
