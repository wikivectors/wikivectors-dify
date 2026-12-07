# WikiVectors for Dify

**Author:** wikivectors
**Version:** 0.1.0
**Type:** tool
**Source:** https://github.com/wikivectors/wikivectors-dify
**Support:** https://wikivectors.com/support (matt@bidwellhq.com)

Fresh English Wikipedia for Dify agents, chatflows and workflows. Ask in plain English
and get the right paragraphs, each with its page link and the exact revision. Pages
are updated within the hour of an edit on Wikipedia.

## Tools

| Tool | What it does | Cost |
|---|---|---|
| **Search Wikipedia** | Best-matching paragraphs by meaning (1 to 20), with title, section, text and a permanent link. Optional: only pages edited in the last N days. | 1 search |
| **Answer from Wikipedia** | A short answer that cites its paragraphs `[1]`, or "No answer" when Wikipedia doesn't cover it. It never guesses. | 5 searches |
| **Get Wikipedia page** | A page by title: the lead, or every section. | 1 search |
| **Get infobox facts** | A page's infobox as label/value facts: born, died, office terms, population, founders. | 1 search |

Each tool returns readable text (for the model) and the full JSON (for workflow nodes).

## Setup

1. Get an API key at [wikivectors.com](https://wikivectors.com/#get-key). Type your
   email and the key comes by email. The free plan has 1,000 searches a month, no card.
2. In Dify, install **WikiVectors** from the Marketplace.
3. Open **Tools → WikiVectors → Authorize** and paste the key (`wv_live_...`).
4. Add the tools to an Agent, or drop them into a workflow as tool nodes.

## Connection requirements

- Network: outbound HTTPS to one fixed host, `https://wikivectors.com` (API endpoints
  under `/v1/`). Self-hosted Dify behind a proxy must allow that host.
- No other services, keys or settings.

## Example

Agent prompt: *"Who is the current president of Brazil? Cite Wikipedia."*
The agent calls **Answer from Wikipedia** and gets (real output, 2026-12-07):

```
Luiz Inácio Lula da Silva is the 39th and current president of Brazil [1]. He was sworn into office on 1 January 2023 [1].
Sources:
[1] President of Brazil: https://en.wikipedia.org/w/index.php?oldid=1383567514
```

## Licence of the text

All text comes from Wikipedia under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Each result carries its link and an `attribution` line. If you show it to people,
keep the link. WikiVectors is not run by the Wikimedia Foundation.

## Privacy

See [PRIVACY.md](PRIVACY.md) and https://wikivectors.com/privacy.

## Links

- API docs: https://wikivectors.com/docs
- MCP server: https://wikivectors.com/docs/mcp
- Python SDK: https://pypi.org/project/wikivectors/
