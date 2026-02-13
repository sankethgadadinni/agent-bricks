# Databricks Agent Bricks Client

This repository contains a lightweight helper around the Databricks Python SDK that makes it easy to query Mosaic AI Agent Bricks deployments using the OpenAI-compatible serving endpoint interface. The class handles workspace authentication, selects the correct serving endpoint, and forwards optional knobs such as `custom_inputs` or `databricks_options` so you can stay aligned with the Agent Framework guidance.

## Features
- Dataclasses for both Personal Access Token (PAT) and Azure service principal auth flows.
- Automatic `WorkspaceClient` construction and OpenAI client retrieval.
- Consistent `query()` surface for Responses (`responses.create`) and Chat (`chat.completions.create`) interfaces with optional streaming.
- Friendly helpers for passing Agent Bricks–specific metadata in `custom_inputs` and runtime tuning in `databricks_options`.

## Installation
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Environment configuration
Copy `.env.example` to `.env` (or export these variables another way) and fill in the values for the auth flow you plan to use:

- `DATABRICKS_HOST` – Workspace URL such as `https://adb-1234567890123456.7.azuredatabricks.net`.
- `AGENT_ENDPOINT` – The deployed Agent Bricks serving endpoint name.
- `DATABRICKS_TOKEN` – PAT with at least `CAN QUERY` on the serving endpoint.
- `ARM_TENANT_ID`, `ARM_CLIENT_ID`, `ARM_CLIENT_SECRET` – Azure Microsoft Entra service principal credentials that have workspace access.

## Usage
```python
import os
from agent_bricks_client import (
    DatabricksAgentClient,
    PersonalAccessTokenAuth,
    AzureServicePrincipalAuth,
)

MESSAGES = [
    {"role": "user", "content": "Summarize urgent tickets since midnight."},
]

# PAT authentication
pat_client = DatabricksAgentClient(
    workspace_url=os.environ["DATABRICKS_HOST"],
    endpoint_name=os.environ["AGENT_ENDPOINT"],
    pat_auth=PersonalAccessTokenAuth(token=os.environ["DATABRICKS_TOKEN"]),
)
print(pat_client.query(MESSAGES))

# Azure service principal authentication
sp_client = DatabricksAgentClient(
    workspace_url=os.environ["DATABRICKS_HOST"],
    endpoint_name=os.environ["AGENT_ENDPOINT"],
    azure_auth=AzureServicePrincipalAuth(
        tenant_id=os.environ["ARM_TENANT_ID"],
        client_id=os.environ["ARM_CLIENT_ID"],
        client_secret=os.environ["ARM_CLIENT_SECRET"],
    ),
)
stream = sp_client.query(MESSAGES, stream=True, interface="responses")
for event in stream:
    print(event)
```

## Tips
- Grant your PAT or service principal `CAN QUERY` access on the serving endpoint before testing.
- Use `custom_inputs` in `DatabricksAgentClient.query()` to route traffic to specific tools or data planes.
- Add `databricks_options` such as `{"temperature": 0.2}` when you need deterministic behavior.
- Pair this helper with the official Agent Framework docs for deeper examples: [Query a deployed agent](https://learn.microsoft.com/en-us/azure/databricks/generative-ai/agent-framework/query-deployed-agent) and [Configure OAuth machine-to-machine authentication](https://learn.microsoft.com/en-us/azure/databricks/dev-tools/service-prin-azure).
