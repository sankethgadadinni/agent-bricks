from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Optional, Sequence, Union

try:
    from databricks.sdk import WorkspaceClient
    from databricks.sdk.core import Config
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "databricks-sdk is required. Install it with `pip install databricks-sdk`."
    ) from exc


@dataclass(frozen=True)
class PersonalAccessTokenAuth:
    """Configuration for Personal Access Token authentication."""

    token: str


@dataclass(frozen=True)
class AzureServicePrincipalAuth:
    """Configuration required for Azure service principal authentication."""

    tenant_id: str
    client_id: str
    client_secret: str


class DatabricksAgentClient:
    """Client helper for interacting with Databricks Agent Bricks deployments."""

    def __init__(
        self,
        *,
        workspace_url: str,
        endpoint_name: str,
        pat_auth: Optional[PersonalAccessTokenAuth] = None,
        azure_auth: Optional[AzureServicePrincipalAuth] = None,
    ) -> None:
        if bool(pat_auth) == bool(azure_auth):
            raise ValueError("Provide either PAT auth or Azure auth configuration.")

        self._workspace_url = workspace_url.rstrip("/")
        self._endpoint_name = endpoint_name
        self._client = self._build_workspace_client(pat_auth, azure_auth)

    def _build_workspace_client(
        self,
        pat_auth: Optional[PersonalAccessTokenAuth],
        azure_auth: Optional[AzureServicePrincipalAuth],
    ) -> WorkspaceClient:
        if pat_auth:
            config = Config(host=self._workspace_url, token=pat_auth.token)
        else:
            assert azure_auth is not None
            config = Config(
                host=self._workspace_url,
                auth_type="azure-client-secret",
                tenant_id=azure_auth.tenant_id,
                client_id=azure_auth.client_id,
                client_secret=azure_auth.client_secret,
            )
        return WorkspaceClient(config=config)

    def query(
        self,
        messages: Sequence[Mapping[str, Union[str, Sequence[Any]]]],
        *,
        stream: bool = False,
        custom_inputs: Optional[Mapping[str, Any]] = None,
        databricks_options: Optional[Mapping[str, Any]] = None,
        interface: str = "responses",
    ) -> Any:
        openai_client = self._client.serving_endpoints.get_open_ai_client()
        payload = {
            "model": self._endpoint_name,
            "input": messages,
        }
        extra_body: dict[str, Any] = {}
        if custom_inputs:
            extra_body["custom_inputs"] = custom_inputs
        if databricks_options:
            extra_body["databricks_options"] = databricks_options
        if extra_body:
            payload["extra_body"] = extra_body

        if interface == "responses":
            return openai_client.responses.create(stream=stream, **payload)
        if interface == "chat":
            if stream:
                return openai_client.chat.completions.create(stream=True, **payload)
            return openai_client.chat.completions.create(**payload)
        raise ValueError("interface must be 'responses' or 'chat'.")

__all__ = [
    "DatabricksAgentClient",
    "PersonalAccessTokenAuth",
    "AzureServicePrincipalAuth",
]
