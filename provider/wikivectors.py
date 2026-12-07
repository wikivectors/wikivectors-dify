from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from tools import wv


class WikiVectorsProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        """A one-result search checks the key (costs 1 search)."""
        try:
            wv.search(credentials.get("wikivectors_api_key") or "", "Wikipedia", limit=1)
        except wv.WikiVectorsError as e:
            raise ToolProviderCredentialValidationError(str(e)) from None
