# Architecture

## Request flow

1. A project backend or frontend sends an app key and an OpenAI-compatible chat request to \`POST /v1/chat/completions\`.
2. The gateway calls the private Secrets API's \`POST /internal/authorize\` to resolve the app key to one app identity.
3. It reads that app's encrypted provider configuration through the Secrets API's internal route. Provider credentials never leave the server-side gateway.
4. The gateway sends the model request to the configured OpenAI-compatible provider endpoint.
5. Token usage is recorded through the Secrets API. When requested, the gateway persists the supplied conversation state in that app's data namespace.

## Provider routing

Use a model name in \`provider/model\` form, for example \`openai/gpt-4o-mini\`, \`groq/llama-3.3-70b-versatile\`, \`openrouter/...\`, or \`ollama/llama3.2\`. The provider's configured \`base_url\` must expose an OpenAI-compatible \`/chat/completions\` route. For Ollama, use its OpenAI-compatible endpoint.

## Trust boundaries

- Project app keys are validated by the Secrets API.
- \`SECRETS_INTERNAL_TOKEN\` is only for gateway-to-Secrets server traffic.
- Upstream model API keys are stored encrypted in the Secrets API and used only by this gateway.
- Never place the internal token or upstream provider credentials in a frontend environment variable that is bundled into browser JavaScript.

## Current limitations

The initial gateway supports non-streaming chat completions only. It does not yet implement streaming, embeddings, image/audio endpoints, per-user authorization, quotas, rate limiting, or provider-specific non-OpenAI request formats. Add those deliberately as requirements emerge.
