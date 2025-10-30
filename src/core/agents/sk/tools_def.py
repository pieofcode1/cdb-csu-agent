""" Tools definition for Semantic Kernel SDK """
from typing import List
from semantic_kernel.functions import kernel_function
from src.core.schema.cdb_models import (
    CosmosDBAccount
)
import src.core.tools.cdb_tools as tools


class CDBToolsPlugin():
    """CosmosDB related tools for Agents."""
    
    @kernel_function
    def get_all_cosmosdb_accounts(self) -> List[CosmosDBAccount]:
        """
        Get all CosmosDB database accounts for a subscription id set in the environment variable.
        Returns:
            List[CosmosDBAccount]: A list of CosmosDB database accounts in the specified subscription.
        """
        return tools.get_all_cosmosdb_accounts()
