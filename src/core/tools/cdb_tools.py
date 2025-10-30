"""CosmosDB database accounts related tools."""
import os
from datetime import datetime, timedelta

from typing import List
from azure.identity import DefaultAzureCredential
from azure.mgmt.cosmosdb import CosmosDBManagementClient

from src.core.schema.cdb_models import *


def get_cosmosdb_client() -> CosmosDBManagementClient:
    """
    Get CosmosDB Management Client using the provided subscription.
    """
    # Get the Azure subscription ID from environment variables or configuration
    subscription = os.getenv("AZURE_SUBSCRIPTION_ID")

    # Create a credential object using DefaultAzureCredential
    credential = DefaultAzureCredential()

    # Create a CosmosDB Management Client with the provided subscription and credential
    client = CosmosDBManagementClient(credential, subscription)

    return client


def get_all_cosmosdb_accounts() -> List[CosmosDBAccount]:
    """
    Get all CosmosDB database accounts for a subscription id set in the environment variable.
    Returns:
        List[CosmosDBAccount]: A list of CosmosDB database accounts in the specified subscription.
    """
    # Find the list of CosmosDB database accounts in the given subscription.
    client = get_cosmosdb_client()
    response = client.database_accounts.list()
    # database_accounts = [vars(account) for account in response]
    database_accounts = [
        CosmosDBAccount(**{
            "name": account.name,
            "resource_group": account.id.split("/")[4],  # Extract resource group from the ID
            "subscription": account.id.split("/")[2],  # Extract subscription from the ID
            "id": account.id,
            "endpoint": account.document_endpoint,
            "location": account.location,
            "type": account.type,
            "kind": account.kind,
            "capacity": vars(account.capacity) if account.capacity else None,
            "system_data": vars(account.system_data) if account.system_data else None,
            "enable_automatic_failover": account.enable_automatic_failover,
            "private_endpoint_connections": ([
                {
                    "id": conn.id,
                    "location": conn.location,
                    "private_endpoint": vars(conn.private_endpoint) if conn.private_endpoint else None,
                    "private_link_service_connection_state": vars(conn.private_link_service_connection_state) if conn.private_link_service_connection_state else None
                } for conn in account.private_endpoint_connections
            ]) if account.private_endpoint_connections else None,
            "public_network_access": account.public_network_access,
            "enable_burst_capacity": account.enable_burst_capacity,
            "enable_per_region_per_partition_autoscale": account.enable_per_region_per_partition_autoscale,
            "capabilities": [capability.name for capability in account.capabilities],
        })
        for account in response
    ]

    return database_accounts

def get_cosmosdb_account_metrics_definitions(account_name: str, resource_group_name: str) -> CosmosDBAccountMetricDefinitionResponse:
    """
    Get a specific CosmosDB account metrics definitions.

    Args:
        account_name (str): The name of the CosmosDB database account.
        resource_group_name (str): The name of the resource group containing the CosmosDB account.

    Returns:
        CosmosDBAccountMetricDefinitionResponse: The available metric definitions of the specified CosmosDB database account.

    """
    # Find the CosmosDB database account in the given subscription.
    client = get_cosmosdb_client()
    response = client.database_accounts.list_metric_definitions(
        account_name=account_name, resource_group_name=resource_group_name
    )
    response = CosmosDBAccountMetricDefinitionResponse(**{
        "account_name": account_name,
        "resource_group": resource_group_name,
        "metric_definitions": [
            CosmosDBAccountMetricDefinition(**{
                "name": metric.name.value,
                "metric_availabilities": [CosmosDBAccountMetricAvailability(**{
                                "time_grain": metric_avail.time_grain,
                                "retention": metric_avail.retention
                            }) for metric_avail in metric.metric_availabilities],
                "unit": metric.unit,
                "primary_aggregation_type": metric.primary_aggregation_type
            }) for metric in response
        ]})

    return response


def get_cosmosdb_account_metric_values(
            account_name: str, resource_group_name: str, metric_name: str, time_grain:str
    ) -> CosmosDBAccountMetricValueResponse:
    """
    Get the metrics of a specific CosmosDB database account by name.

    Args:
        account_name (str): The name of the CosmosDB database account.
        resource_group_name (str): The name of the resource group containing the CosmosDB account.
        metric_name (str): The name of the metric to retrieve.
        timespan (str): The time span for which to retrieve the metrics.

    Returns:
        CosmosDBAccountMetricValueResponse: The metrics of the specified CosmosDB database account.

    """
    # Find the CosmosDB database account metrics in the given subscription.
    client = get_cosmosdb_client()
    # Parse the timespan to get start and end time
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(days=7)
    filter_criteria = f"(name.value eq '{metric_name}') and timeGrain eq duration'{time_grain}' and startTime eq '{start_time.isoformat()}' and endTime eq '{end_time.isoformat()}'"
    # print(f"Filter: {filter_criteria}")
    response = client.database_accounts.list_metrics(
        resource_group_name=resource_group_name,
        account_name=account_name,
        filter=filter_criteria
    )
    response = [
        CosmosDBAccountMetricValueResponse(**{
            "account_name": account_name,
            "resource_group": resource_group_name,
            "metric_name": item.name.value,
            "time_grain": item.time_grain,
            "unit": item.unit,
            "start_time": item.start_time.isoformat() if item.start_time else None,
            "end_time": item.end_time.isoformat() if item.end_time else None,
            "metric_values": [
                CosmosDBAccountMetricValue(**{
                    "timestamp": value.timestamp.isoformat() if value.timestamp else None,
                    "total": value.total,
                    "average": value.average,
                    "minimum": value.minimum,
                    "maximum": value.maximum,
                    "count": value.count
                }) for value in item.metric_values
            ]
        }) for item in response]

    return response


def get_cosmosdb_account_usages(
            account_name: str, resource_group_name: str
    ) -> CosmosDBAccountUsageResponse:
    """
    Get the usages of a specific CosmosDB database account by name.

    Args:
        account_name (str): The name of the CosmosDB database account.
        resource_group_name (str): The name of the resource group containing the CosmosDB account.

    Returns:
        CosmosDBAccountUsageResponse: The usages of the specified CosmosDB database account.

    """
    # Find the CosmosDB database account usage in the given subscription.
    client = get_cosmosdb_client()
    response = client.database_accounts.list_usages(
        account_name=account_name,
        resource_group_name=resource_group_name  # Resource group is not required for listing usages
    )
    response = CosmosDBAccountUsageResponse(**{
        "account_name": account_name,
        "resource_group": resource_group_name,
        "usages": [CosmosDBAccountUsage(**{
            "name": usage.name.value,
            "unit": usage.unit,
            "limit": usage.limit,
            "current_value": usage.current_value
        }) for usage in response]
    })

    return response
