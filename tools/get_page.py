from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools import wv


class WikiVectorsGetPageTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        data = wv.page(
            self.runtime.credentials.get("wikivectors_api_key", ""),
            tool_parameters.get("title") or "",
            full=bool(tool_parameters.get("full")),
        )
        yield self.create_text_message(wv.format_page(data))
        yield self.create_json_message(data)
