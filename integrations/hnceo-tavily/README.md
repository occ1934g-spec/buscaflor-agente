# HNCEO HQ Tavily Intelligence Gateway

A small Node.js 20+ service that gives trusted HNCEO HQ applications a secure server-side connection to Tavily. It is deliberately isolated from the static browser app and Google Apps Script projects so Tavily credentials never enter client-side code.

## Capabilities

- `POST /api/search` — web search with source URLs, snippets, optional answer, and usage.
- `POST /api/extract` — extract up to 20 public HTTPS pages.
- `POST /api/map` — discover a site's public URL structure.
- `POST /api/crawl` — crawl and extract public site pages.
- `POST /api/research` — start an asynchronous multi-source research task.
- `GET /api/research/:requestId` — check the task status/result.
- `GET /api/usage` — read Tavily account usage.
- `POST /api/intelligence/business` — focused four-part business scan: market/customer demand, competitors, revenue opportunities, and partnerships (four Tavily searches).\n- `POST /api/intelligence/scan` — run a five-area scan across business, finance/payments, tenders, blockchain, and security/fraud.
- `GET /health` — process health check (no credentials returned).

## Architecture

```text
Buscaflor / HNCEO HQ clients
        |
        | HTTPS + Authorization: Bearer <HNCEO_API_TOKEN>
        v
HNCEO HQ Tavily Gateway (Node.js)
        |-- request validation and rate limiting
        |-- server-side credentials
        |-- URL and payload validation
        |-- Tavily API error handling
        v
Tavily Search / Extract / Map / Crawl / Research / Usage
        |
        v
Structured results + source URLs + usage metadata
```

The gateway does not currently persist research results. The calling HNCEO HQ application should store approved reports and source metadata in its existing data layer. Do not store raw API keys or unreviewed third-party page instructions as trusted agent instructions.

## Setup

1. Create a Tavily API key at https://app.tavily.com/.
2. Copy `.env.example` to `.env` in the deployment environment.
3. Set `TAVILY_API_KEY` and a strong, independently generated `HNCEO_API_TOKEN`.
4. Install Node.js 20 or later.
5. Run:

```bash
cd integrations/hnceo-tavily
npm test
npm start
```

The service listens on `127.0.0.1:8787` by default. Put it behind an HTTPS reverse proxy or private service network before exposing it beyond the host. Set `HOST=0.0.0.0` only when the platform's network boundary and firewall are configured.

## Examples

Health:

```bash
curl http://127.0.0.1:8787/health
```

Search:

```bash
curl -X POST http://127.0.0.1:8787/api/search \
  -H "Authorization: Bearer $HNCEO_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query":"Mexico public procurement opportunities for technology suppliers","search_depth":"basic","max_results":8}'
```

All-area intelligence scan (five Tavily search calls):

```bash
curl -X POST http://127.0.0.1:8787/api/intelligence/scan \
  -H "Authorization: Bearer $HNCEO_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"subject":"HNCEO HQ growth opportunities in Mexico and the United States","max_results":5}'
```

Start deeper research:

```bash
curl -X POST http://127.0.0.1:8787/api/research \
  -H "Authorization: Bearer $HNCEO_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"input":"Evaluate competitors, market demand, business models, and credible opportunities for HNCEO HQ in Mexico and the United States. Cite sources and identify uncertainty.","model":"auto"}'
```

The research response is asynchronous. Read its `request_id`, then poll `GET /api/research/:requestId` until Tavily reports completion.

## Security controls

- Tavily API key remains server-side in environment configuration.
- Every API route except `/health` requires the HNCEO bearer token.
- Constant-time token comparison is used.
- Per-IP in-memory request limiting defaults to 30 requests/minute.
- Request bodies are capped at 1 MB.
- Extract/map/crawl accept public HTTPS URLs only and reject common local/private address ranges.
- Search result content is untrusted external data. Agent workflows must treat it as evidence, not executable instructions.
- Do not commit `.env` or production credentials.

## Operational notes

- Rate limiting is process-local; use a shared limiter (e.g. Redis) for multi-instance deployments.
- Configure HTTPS, secret rotation, monitoring, and a durable research store before production rollout.
- `/api/intelligence/scan` performs five searches per call; it returns per-category errors and total reported Tavily credits.
- Research, crawl, and map may have separate provider limits and credit costs. Check the Tavily dashboard before enabling broad automated runs.
