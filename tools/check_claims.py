from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools import wv


class WikiVectorsCheckClaimsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        data = wv.checks(
            self.runtime.credentials.get("wikivectors_api_key", ""),
            tool_parameters.get("claims") or "",
            check_type=tool_parameters.get("check_type") or "yes_no",
            options=tool_parameters.get("options") or None,
        )
        yield self.create_text_message(wv.format_checks(data))
        yield self.create_json_message(data)
