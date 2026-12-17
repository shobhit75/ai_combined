# AI Combined — Central AI Gateway

Shared AI API for the project suite. Project frontends will call this service rather than integrating individual model providers.

The gateway validates each project's app key through the private Secrets & Data API, retrieves provider credentials server-to-server, calls configured OpenAI-compatible model endpoints, and can persist conversation history in the shared data store.

## Planned runtime

- FastAPI + HTTPX
- One OpenAI-compatible `POST /v1/chat/completions` endpoint
- Provider routing using `provider/model` model names
- Provider credentials retrieved from the private Secrets API
- Optional persisted conversation history
- `/healthz` and `/health/ready`

Only configure provider credentials in the Secrets API. Never put provider keys in a browser bundle or commit them to this repository.

See `docs/architecture.md` and `.env.example` for setup and the integration contract.
