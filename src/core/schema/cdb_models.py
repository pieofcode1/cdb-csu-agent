"""CosmosDB database accounts related schema."""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class CosmosDBAnalysisProfile(BaseModel):
    """Model representing the analysis profile for a CosmosDB account."""
    # model_config = ConfigDict(extra='allow')  # Allow extra properties
    model_config = ConfigDict(
        extra='forbid',  # Don't allow extra properties
        json_schema_extra={
            "additionalProperties": False
        }
    )
    
    subscription_id: str = Field(..., description="Subscription ID of the CosmosDB account")
    resource_group: str = Field(..., description="Resource group of the CosmosDB account")
    excluded_accounts: Optional[List[str]] = Field(None, description="List of CosmosDB accounts to exclude from the analysis")


class AnalysisReport(BaseModel):
    """Markdown analysis report"""
    # model_config = ConfigDict(extra='allow')  # Allow extra properties
    model_config = ConfigDict(
        extra='forbid',  # Don't allow extra properties
        json_schema_extra={
            "additionalProperties": False
        }
    )

    markdown: str


class CosmosDBCapacity(BaseModel):
    """Capacity configuration for CosmosDB account"""
    model_config = ConfigDict(
        extra='forbid',
        json_schema_extra={"additionalProperties": False}
    )
    
    total_throughput_limit: Optional[int] = Field(None, description="Total throughput limit")
    provisioned_throughput: Optional[int] = Field(None, description="Provisioned throughput")
    serverless: Optional[bool] = Field(None, description="Is serverless configuration")


class PrivateEndpointConnection(BaseModel):
    """Model representing a private endpoint connection for a CosmosDB account."""
    # model_config = ConfigDict(extra='allow')  # Allow extra properties
    model_config = ConfigDict(
        extra='forbid',  # Don't allow extra properties
        json_schema_extra={
            "additionalProperties": False
        }
    )

    id: str = Field(..., description="Resource ID of the private endpoint connection")
    location: Optional[str] = Field(None, description="Azure region of the private endpoint connection")
    private_endpoint: Optional[Dict[str, Any]] = Field(None, description="Details of the private endpoint")
    private_link_service_connection_state: Optional[Dict[str, Any]] = Field(
        None, description="State of the private link service connection"
    )

class CosmosDBAccount(BaseModel):
    """Model representing a CosmosDB account."""
    # model_config = ConfigDict(extra='allow')  # Allow extra properties
    model_config = ConfigDict(
        extra='forbid',  # Don't allow extra properties
        json_schema_extra={
            "additionalProperties": False
        }
    )

    name: str = Field(..., description="Name of the CosmosDB account")
    resource_group: str = Field(..., description="Resource group of the CosmosDB account")
    subscription: str = Field(..., description="Subscription ID of the CosmosDB account")
    id: str = Field(..., description="Resource ID of the CosmosDB account")
    endpoint: Optional[str] = Field(None, description="Document endpoint URI for the CosmosDB account")
    location: Optional[str] = Field(None, description="Azure region of the CosmosDB account")
    type: Optional[str] = Field(None, description="Resource type of the CosmosDB account")
    kind: Optional[str] = Field(None, description="Kind of the CosmosDB account such as 'GlobalDocumentDB', 'MongoDB', 'Table', 'Gremlin, 'Cassandra'.") 
    capacity: Optional[Dict[str, Any]] = Field(None, description="Capacity configuration of the CosmosDB account")
    system_data: Optional[Dict[str, Any]] = Field(None, description="System metadata for the CosmosDB account")
    enable_automatic_failover: Optional[bool] = Field(
        None, description="Indicates if automatic failover is enabled"
    )
    private_endpoint_connections: Optional[List[PrivateEndpointConnection]] = Field(
        None, description="List of private endpoint connections"
    )
    public_network_access: Optional[str] = Field(
        None, description="Public network access setting"
    )
    enable_burst_capacity: Optional[bool] = Field(
        None, description="Indicates if burst capacity is enabled"
    )
    enable_per_region_per_partition_autoscale: Optional[bool] = Field(
        None, description="Indicates if per-region per-partition autoscale is enabled"
    )
    capabilities: List[str] = Field(
        default_factory=list, description="List of capabilities enabled for the CosmosDB account"
    )

class CosmosDBAccountInfo(BaseModel):
    """Model representing a collection of CosmosDB accounts."""
    # model_config = ConfigDict(extra='allow')  # Allow extra properties
    model_config = ConfigDict(
        extra='forbid',  # Don't allow extra properties
        json_schema_extra={
            "additionalProperties": False
        }
    )

    accounts: List[CosmosDBAccount] = Field(..., description="List of CosmosDB accounts")


class CosmosDBAccountMetricAvailability(BaseModel):
    """Model representing the availability of a metric for a CosmosDB account."""
    # model_config = ConfigDict(extra='allow')  # Allow extra properties
    model_config = ConfigDict(
        extra='forbid',  # Don't allow extra properties
        json_schema_extra={
            "additionalProperties": False
        }
    )

    time_grain: str = Field(..., description="Time grain for the metric availability")
    retention: str = Field(..., description="Retention period for the metric availability")


class CosmosDBAccountMetricDefinition(BaseModel):
    """Model representing a single metric definition for a CosmosDB account."""
    # model_config = ConfigDict(extra='allow')  # Allow extra properties
    model_config = ConfigDict(
        extra='forbid',  # Don't allow extra properties
        json_schema_extra={
            "additionalProperties": False
        }
    )

    name: str = Field(..., description="Name of the metric")
    metric_availabilities: List[CosmosDBAccountMetricAvailability] = Field(..., description="Value of the metric")
    unit: Optional[str] = Field(None, description="Unit of the metric value")
    primary_aggregation_type: Optional[str] = Field(None, description="Aggregation type of the metric")


class CosmosDBAccountMetricDefinitionResponse(BaseModel):
    """Model representing metrics definitions for a CosmosDB account."""
    # model_config = ConfigDict(extra='allow')  # Allow extra properties
    model_config = ConfigDict(
        extra='forbid',  # Don't allow extra properties
        json_schema_extra={
            "additionalProperties": False
        }
    )

    account_name: str = Field(..., description="Name of the CosmosDB account")
    resource_group: str = Field(..., description="Resource group of the CosmosDB account")
    metric_definitions: List[CosmosDBAccountMetricDefinition] = Field(
        ..., description="Available Metrics data for the CosmosDB account"
    )


class CosmosDBAccountUsage(BaseModel):
    """Model representing a single usage metric for a CosmosDB account."""
    # model_config = ConfigDict(extra='allow')  # Allow extra properties
    model_config = ConfigDict(
        extra='forbid',  # Don't allow extra properties
        json_schema_extra={
            "additionalProperties": False
        }
    )

    name: str = Field(..., description="Name of the usage metric")
    unit: str = Field(..., description="Unit of the usage metric")
    current_value: int = Field(..., description="Current value of the usage metric")
    limit: int = Field(..., description="Limit for the usage metric")

class CosmosDBAccountUsageResponse(BaseModel):
    """Model representing the usage of a CosmosDB account."""
    # model_config = ConfigDict(extra='allow')  # Allow extra properties
    model_config = ConfigDict(
        extra='forbid',  # Don't allow extra properties
        json_schema_extra={
            "additionalProperties": False
        }
    )

    account_name: str = Field(..., description="Name of the CosmosDB account")
    resource_group: str = Field(..., description="Resource group of the CosmosDB account")
    usages: List[CosmosDBAccountUsage] = Field(
        ..., description="List of usage metrics for the CosmosDB account"
    )


class CosmosDBAccountMetricValue(BaseModel):
    """Model representing a single metric value for a CosmosDB account."""
    # model_config = ConfigDict(extra='allow')  # Allow extra properties
    model_config = ConfigDict(
        extra='forbid',  # Don't allow extra properties
        json_schema_extra={
            "additionalProperties": False
        }
    )

    timestamp: str = Field(..., description="Timestamp of the metric value")
    total: Optional[float] = Field(..., description="Total value of the metric")
    average: Optional[float] = Field(..., description="Average value of the metric")
    minimum: Optional[float] = Field(..., description="Minimum value of the metric")
    maximum: Optional[float] = Field(..., description="Maximum value of the metric")
    count: Optional[int] = Field(..., description="Count of the metric values")


class CosmosDBAccountMetricValueResponse(BaseModel):
    """Model representing the metric values of a CosmosDB account."""
    # model_config = ConfigDict(extra='allow')  # Allow extra properties
    model_config = ConfigDict(
        extra='forbid',  # Don't allow extra properties
        json_schema_extra={
            "additionalProperties": False
        }
    )

    account_name: str = Field(..., description="Name of the CosmosDB account")
    resource_group: str = Field(..., description="Resource group of the CosmosDB account")
    metric_name: str = Field(..., description="Name of the metric")
    unit: Optional[str] = Field(None, description="Unit of the metric value")
    time_grain: str = Field(..., description="Time grain for the metric values")
    start_time: str = Field(..., description="Start time for the metric values")
    end_time: str = Field(..., description="End time for the metric values")
    metric_values: List[CosmosDBAccountMetricValue] = Field(
        ..., description="List of metric values for the specified CosmosDB account"
    )
