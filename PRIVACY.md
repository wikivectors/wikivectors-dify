# Privacy

This plugin sends your tool inputs (search text, questions, page titles) and your
WikiVectors API key to the WikiVectors API at `https://wikivectors.com` over HTTPS.
It sends nothing else and stores nothing itself.

What WikiVectors does with it, in short:

- The text of searches and questions sent with an API key is **not stored**. Calls are
  counted per key, for billing and the usage meter.
- Server logs keep a request id, the time, the call's duration and the result count,
  not your search text or key.
- `/v1/search`, page, infobox facts and data table lookups never leave WikiVectors' servers.
- The **Answer** and **Check claims** tools use an outside AI model: the question or claims and the Wikipedia
  paragraphs found go to OpenRouter and the model's maker. Your key and email are not
  sent with them. Use the Search, Page, Facts or Tables tools if that matters for your users.
- Your data is never sold or used to train AI models.

Full policy: https://wikivectors.com/privacy

All returned text comes from Wikipedia under CC BY-SA 4.0, with its link.
