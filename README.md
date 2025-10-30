# Cosmos DB CSU Agent 🚀

An intelligent Azure Cosmos DB analysis agent powered by OpenAI that helps Customer Success Units (CSU) analyze, monitor, and optimize Cosmos DB deployments across Azure subscriptions.

## 📋 Overview

The Cosmos DB CSU Agent is a sophisticated multi-agent system that automates the analysis of Azure Cosmos DB resources. It provides comprehensive insights into account configurations, performance metrics, cost optimization opportunities, and compliance recommendations.

### 🎯 Key Features

- **🔍 Automated Discovery**: Automatically discovers and catalogs Cosmos DB accounts across subscriptions
- **📊 Performance Analysis**: Analyzes metrics, usage patterns, and performance characteristics
- **💰 Cost Optimization**: Identifies cost-saving opportunities and provides recommendations
- **🛡️ Security & Compliance**: Checks security configurations and compliance posture
- **📝 Intelligent Reporting**: Generates comprehensive markdown reports with actionable insights
- **🤖 Multi-Agent Architecture**: Specialized agents for different analysis domains
- **🔐 Azure AD Integration**: Secure authentication using Azure Active Directory

## 🏗️ Architecture

The system uses a sophisticated multi-agent architecture built on OpenAI Agents SDK:

### Agent Roles

1. **🛡️ Safety Check Agent**: Validates input safety and relevance
2. **📋 Profile Extractor Agent**: Extracts analysis profiles from user requirements
3. **📊 Planning Agent**: Orchestrates analysis workflows and resource gathering
4. **📈 Reporting Agent**: Generates comprehensive analysis reports

### Core Components

```
src/
├── core/
│   ├── agents/           # Agent implementations
│   │   ├── profiler.py   # Main agent definitions
│   │   └── cdb_tools.py  # Cosmos DB tools and functions
│   ├── schema/           # Data models
│   │   ├── cdb_models.py # Cosmos DB data models
│   │   └── common.py     # Common schemas
│   └── utils/           # Utilities
│       ├── prompts.py   # Agent prompts
│       └── logging_hooks.py # Logging utilities
├── notebooks/           # Jupyter notebooks for development
└── scripts/            # Entry point scripts
```

## 🚀 Quick Start

### Prerequisites

- Python 3.13+
- Azure subscription with Cosmos DB resources
- Azure OpenAI or OpenAI API access
- UV package manager

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd cdb-csu-agent

# Install dependencies using UV
uv sync

# Activate virtual environment
uv shell
```

### 2. Configuration

Create a `.env` file in the project root:

```env
# Azure OpenAI Configuration
AZURE_AI_API_VERSION=2024-10-21
AI_FOUNDRY_OPENAI_ENDPOINT=https://your-endpoint.openai.azure.com/
GPT_MODEL_DEPLOYMENT_NAME=gpt-4o
O3_MODEL_DEPLOYMENT_NAME=o3-mini

# Azure Credentials (using DefaultAzureCredential)
AZURE_SUBSCRIPTION_ID=your-subscription-id
AZURE_TENANT_ID=your-tenant-id
```

### 3. Authentication

The agent uses Azure Default Credential. Ensure you're authenticated:

```bash
az login
```

### 4. Running the Agent

```bash
# Run the main script
uv run python src/scripts/main.py

# Or run interactively with Jupyter
jupyter lab src/notebooks/cdb-agent.ipynb
```

## 🎮 Usage Examples

### Interactive Notebook

The easiest way to get started is with the Jupyter notebooks:

```bash
# Start Jupyter Lab
jupyter lab

# Open and run notebooks/cdb-agent.ipynb
```

### Programmatic Usage

```python
import asyncio
from src.scripts.main import main

# Run analysis
results = asyncio.run(main())
```

### CLI Usage

```bash
# Analyze specific subscription
uv run -m src.scripts.main 

```

## 📊 Sample Analysis Output

The agent generates comprehensive reports including:

### Account Overview
- Resource inventory and distribution
- API types and configurations
- Geographic distribution

### Performance Analysis
- Request unit utilization
- Storage consumption patterns
- Query performance metrics

### Cost Optimization
- Underutilized resources
- Scaling recommendations
- Reserved capacity opportunities

### Security & Compliance
- Network access configurations
- Private endpoint usage
- Encryption settings
- Backup configurations

## 🛠️ Development

### Project Structure

```
cdb-csu-agent/
├── src/
│   ├── core/
│   │   ├── agents/       # Agent implementations
│   │   ├── schema/       # Pydantic data models
│   │   └── utils/        # Utilities and prompts
│   ├── notebooks/        # Development notebooks
│   └── scripts/          # Entry points
├── pyproject.toml        # Project configuration
├── uv.lock              # Lock file
└── README.md            # This file
```

### Adding New Agents

1. Define agent in `src/core/agents/profiler.py`
2. Add required schemas to `src/core/schema/`
3. Create prompts in `src/core/utils/prompts.py`
4. Add tools to `src/core/agents/cdb_tools.py`

### Custom Analysis Profiles

Extend the `CosmosDBAnalysisProfile` model:

```python
class CustomAnalysisProfile(CosmosDBAnalysisProfile):
    custom_filters: Optional[List[str]] = None
    analysis_depth: str = "standard"  # basic, standard, deep
```

## 🔧 Configuration

### Agent Configuration

Agents can be configured via environment variables:

```env
# Model configurations
GPT_MODEL_DEPLOYMENT_NAME=gpt-4o
O3_MODEL_DEPLOYMENT_NAME=o3-mini

# Agent behavior
ENABLE_TRACING=false
MAX_AGENT_TURNS=10
AGENT_TIMEOUT=300
```

### Azure Resource Access

Ensure your Azure identity has the following permissions:

- `Cosmos DB Account Reader` on target subscriptions
- `Monitoring Reader` for metrics access
- `Cost Management Reader` for cost analysis

## 🧪 Testing

### Unit Tests

```bash
# Run unit tests
uv run pytest tests/

# Run with coverage
uv run pytest --cov=src tests/
```

### Integration Tests

```bash
# Test with live Azure resources
uv run python tests/integration/test_live_analysis.py
```

### Notebook Testing

Interactive testing available in:
- `notebooks/cdb-agent.ipynb` - Main analysis workflow
- `notebooks/triage-agent.ipynb` - Agent routing examples
- `notebooks/aoai-agents-test.ipynb` - OpenAI Agents SDK examples

## 🔄 Updates

### Upgrading Dependencies

```bash
# Upgrade all packages
uv sync --upgrade

# Upgrade specific packages
uv add openai@latest
uv add azure-identity@latest
```

### Agent Updates

The agent system supports hot-reloading of prompts and configurations without restart.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Add tests for new functionality
5. Commit your changes: `git commit -m 'Add amazing feature'`
6. Push to the branch: `git push origin feature/amazing-feature`
7. Open a Pull Request

## 📚 Documentation

### Additional Resources

- [OpenAI Agents SDK Documentation](https://github.com/openai/agents)
- [Azure Cosmos DB SDK for Python](https://docs.microsoft.com/en-us/azure/cosmos-db/sql-api-sdk-python)
- [Azure Identity Documentation](https://docs.microsoft.com/en-us/python/api/azure-identity)

### API Reference

- **Agent Classes**: See `src/core/agents/profiler.py`
- **Data Models**: See `src/core/schema/cdb_models.py`
- **Tools & Functions**: See `src/core/agents/cdb_tools.py`

## 🐛 Troubleshooting

### Common Issues

**Authentication Errors**
```bash
# Ensure you're logged in to Azure
az login
az account show
```

**Package Version Conflicts**
```bash
# Clear cache and reinstall
uv cache clean
rm uv.lock
uv sync
```

**Agent Timeout Issues**
```env
# Increase timeout in .env
AGENT_TIMEOUT=600
```

### Debug Mode

Enable detailed logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Microsoft for Semantic Kernel SDK
- OpenAI for the Agents SDK
- Microsoft Azure team for Cosmos DB APIs
- UV team for the excellent package manager
- Python

---

**Made with ❤️ for Azure Cosmos DB Customer Success**
