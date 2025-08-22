import asyncio
from typing import Any, Dict

import aiohttp

from ...core.logging import get_logger
from ...models.domain import AgentCapability
from .base import BaseAgent

logger = get_logger(__name__)

class DataFetcherAgent(BaseAgent):

    def __init__(self):
        capabilities = [
            AgentCapability(
                name="http_fetch",
                description="Fetch data from HTTP endpoints",
                parameters={
                    "url": {"type": "string", "required": True},
                    "method": {"type": "string", "default": "GET"},
                    "headers": {"type": "object", "default": {}},
                    "timeout": {"type": "number", "default": 30}
                }
            ),
            AgentCapability(
                name="file_read",
                description="Read data from files",
                parameters={
                    "file_path": {"type": "string", "required": True},
                    "encoding": {"type": "string", "default": "utf-8"}
                }
            )
        ]

        super().__init__(
            agent_type="data_fetcher",
            capabilities=capabilities,
            description="Fetches data from HTTP endpoints and files",
            max_concurrent_tasks=5
        )

    async def _execute_impl(self, parameters: Dict[str, Any]) -> Dict[str, Any]:

        fetch_type = parameters.get("type", "http")

        if fetch_type == "http":
            return await self._fetch_http(parameters)
        elif fetch_type == "file":
            return await self._fetch_file(parameters)
        else:
            raise ValueError(f"Unsupported fetch type: {fetch_type}")

    async def _validate_parameters(self, parameters: Dict[str, Any]) -> None:

        fetch_type = parameters.get("type", "http")

        if fetch_type == "http":
            if "url" not in parameters:
                raise ValueError("URL is required for HTTP fetch")
        elif fetch_type == "file":
            if "file_path" not in parameters:
                raise ValueError("file_path is required for file fetch")
        else:
            raise ValueError(f"Unsupported fetch type: {fetch_type}")

    async def _fetch_http(self, parameters: Dict[str, Any]) -> Dict[str, Any]:

        url = parameters["url"]
        method = parameters.get("method", "GET").upper()
        headers = parameters.get("headers", {})
        timeout = parameters.get("timeout", 30)
        data = parameters.get("data")

        logger.info(f"Fetching data from {url} using {method}")

        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=timeout)) as session:
                async with session.request(method, url, headers=headers, json=data) as response:
                    response_data = {
                        "status_code": response.status,
                        "headers": dict(response.headers),
                        "url": str(response.url)
                    }

                    try:
                        content = await response.json()
                        response_data["content"] = content
                        response_data["content_type"] = "json"
                    except:
                        content = await response.text()
                        response_data["content"] = content
                        response_data["content_type"] = "text"

                    return {
                        "success": True,
                        "data": response_data,
                        "fetch_type": "http",
                        "source": url
                    }

        except asyncio.TimeoutError:
            raise RuntimeError(f"HTTP request to {url} timed out after {timeout} seconds")
        except Exception as e:
            raise RuntimeError(f"HTTP fetch failed: {str(e)}")

    async def _fetch_file(self, parameters: Dict[str, Any]) -> Dict[str, Any]:

        file_path = parameters["file_path"]
        encoding = parameters.get("encoding", "utf-8")

        logger.info(f"Reading file: {file_path}")

        try:
            loop = asyncio.get_event_loop()

            def read_file():
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read()

            content = await loop.run_in_executor(None, read_file)

            return {
                "success": True,
                "data": {
                    "content": content,
                    "file_path": file_path,
                    "encoding": encoding,
                    "size": len(content)
                },
                "fetch_type": "file",
                "source": file_path
            }

        except FileNotFoundError:
            raise RuntimeError(f"File not found: {file_path}")
        except PermissionError:
            raise RuntimeError(f"Permission denied reading file: {file_path}")
        except UnicodeDecodeError:
            raise RuntimeError(f"Failed to decode file {file_path} with encoding {encoding}")
        except Exception as e:
            raise RuntimeError(f"File read failed: {str(e)}")