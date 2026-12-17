# AI Combined — Central AI Gateway

Centralized AI gateway for the project suite. Each project will call one stable API instead of maintaining separate model-provider integrations.

## Features

- OpenAI-compatible \`POST /v1/chat/completions\`.
- Provider routing via \`provider/model\` model names.
- App-key authorization through the private \`secrets\` service.
- Provider credentials fetched server-to-server from encrypted storage.
- Optional conversation persistence in the shared database.
- Usage telemetry sent to the shared backend.
- Health and readiness endpoints.

## Local setup

1. Start the Secrets API and PostgreSQL first.
2. Copy \`.env.example\` to \`.env\`.
3. Set \`SECRETS_API_URL\` and the exact same internal token configured as \`INTERNAL_SERVICE_TOKEN\` in the Secrets API.
4. Create a Python virtual environment and install \`pip install -r requirements.txt\`.
5. Run \`uvicorn app.main:app --reload --port 8001\`.
6. Open \`http://localhost:8001/docs\`.

## Configure an AI provider

Register an app in the Secrets API, then save that app's provider configuration through its admin endpoint. Example provider configuration:

\`\`\`json
{
  "api_key": "provider-key-from-your-provider",
  "base_url": "https://api.openai.com/v1",
  "default_model": "gpt-4o-mini"
}
\`\`\`

The provider key is sent to the Secrets API over an admin-only channel and is encrypted at rest. Do not commit it to this repository.

## Call the gateway

Send \`POST /v1/chat/completions\` with \`X-App-Key\` and a normal OpenAI-compatible chat payload. Use a model such as \`openai/gpt-4o-mini\` or \`ollama/llama3.2\`.

See [architecture](docs/architecture.md) and [integration contract](docs/integration.md) before connecting project frontends.

## Current scope

The first release is a non-streaming chat gateway for OpenAI-compatible providers. Streaming, embeddings, media endpoints, per-user identity, rate limiting, and production quotas are not implemented yet.
