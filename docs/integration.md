# Project integration contract

## Environment

Configure the AI gateway with:

- \`SECRETS_API_URL\`: private Secrets API base URL.
- \`SECRETS_INTERNAL_TOKEN\`: same value as \`INTERNAL_SERVICE_TOKEN\` on the Secrets API.
- \`DEFAULT_PROVIDER\`: used when a model name does not include a provider prefix.
- \`CORS_ORIGINS\`: comma-separated allowed browser origins.

## Chat request

\`\`\`http
POST /v1/chat/completions
Content-Type: application/json
X-App-Key: sk_app_...
\`\`\`

\`\`\`json
{
  "model": "openai/gpt-4o-mini",
  "messages": [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Explain recursion with an example."}
  ],
  "temperature": 0.3
}
\`\`\`

The response follows the standard OpenAI chat-completion JSON shape.

## Persistent conversations

Send the complete current message history with \`persist: true\` and a stable \`conversation_id\`. The gateway stores the supplied messages plus the returned assistant message under the app's \`conversations\` namespace in the Secrets API.

\`\`\`json
{
  "model": "openai/gpt-4o-mini",
  "messages": [{"role":"user","content":"Hello"}],
  "persist": true,
  "conversation_id": "user-123-session-1"
}
\`\`\`

## Authentication and browser clients

Send the app key with \`X-App-Key\` or \`Authorization: Bearer ...\`. For a public browser application, assume any key shipped in browser JavaScript can be extracted. Do not use a key with access to private user data directly in a browser bundle. Prefer a project backend/API route that injects the app key server-side. Restrict CORS to known origins, rotate keys when exposed, and keep all service tokens private.


## Structured JSON output

Projects that need machine-readable results can request the OpenAI-compatible `response_format` field. The gateway validates the mode and forwards it to the selected provider.

```json
{
  "model": "openai/gpt-4o-mini",
  "messages": [
    {"role":"system","content":"Return media metadata as JSON."},
    {"role":"user","content":"Summarize this short nature clip."}
  ],
  "response_format": {"type":"json_object"}
}
```

Supported modes are `text`, `json_object`, and `json_schema` (with a provider-compatible `json_schema` object). Provider support varies by model; unsupported modes are returned as a provider error rather than silently coerced.
