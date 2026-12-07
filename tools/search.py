from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools import wv


class WikiVectorsSearchTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        data = wv.search(
            self.runtime.credentials.get("wikivectors_api_key", ""),
            tool_parameters.get("query") or "",
            limit=tool_parameters.get("limit") or 5,
            max_age_days=tool_parameters.get("max_age_days"),
        )
        yield self.create_text_message(wv.format_search(data))
        yield self.create_json_message(data)
