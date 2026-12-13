from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools import wv


class WikiVectorsGetTablesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        table = tool_parameters.get("table")
        max_rows = tool_parameters.get("max_rows") or 20
        data = wv.tables(
            self.runtime.credentials.get("wikivectors_api_key", ""),
            tool_parameters.get("title") or "",
            table=int(table) if table not in (None, "") else None,
        )
        yield self.create_text_message(wv.format_tables(data, max_rows=int(max_rows)))
        yield self.create_json_message(data)
