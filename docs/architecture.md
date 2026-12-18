# Local architecture and trust boundaries

Next.js App Router serves the synthetic fixture library, interactive workspace, method notes and offline benchmark. FastAPI owns the /api/v1 contract. make schema emits OpenAPI JSON and TypeScript declarations. The client uses a small fetch adapter. Docker Compose runs PostgreSQL 17 on loopback. Alembic migration chain m0 → m1 → m6 creates probe, workspace and work-queue tables and restricted application and worker roles.

## Request lifecycle

1. The local browser generates a 256-bit bearer secret. The API derives a subject digest. POST /workspaces returns the caller's single private workspace. PostgreSQL requests use transaction-local role and identity settings, row-level policies and explicit workspace IDs.
2. Drafts live in browser storage. POST /power/calculate is stateless. POST /workspaces/{wid}/plans freezes the specification and method inputs, including version and SHA-256. Revisions require the preceding version and are exploratory. The application role cannot update locked records.
3. Synthetic CSV preview validates column aliases, bounds, assignments and follow-up. The browser resends the file on confirmation, which verifies the summary digest. Raw IDs are replaced by workspace-specific HMAC-SHA256 values. This is pseudonymization. The API never stores the original file in PostgreSQL. Multipart temporary files are request-scoped.
4. Confirmation or simulation creates an idempotent job keyed by plan and inputs. A worker claims one job using SKIP LOCKED, renews a five-minute lease every minute and fences completion by attempt number. Three attempts are allowed. Completion commits a snapshot and result together. The private simulation truth object stays separate from model features. Large synthetic files are bounded to 50 MB and 100,000 rows.
5. Results and reviews reference composite workspace keys. Review history is append-only through the API. Reports contain summaries, provenance and caveats. The evidence guide only returns allowlisted stored fields. There is no arbitrary retrieval, prompt execution or provider connection.
6. Workspace deletion requires a matching confirmation ID and cascades through plans, jobs, snapshots and decisions. Browser settings also clear that draft and key. Exported copies and backups are outside this cascade.

## Deployment boundary

This release is local-only. APP_ENV=local enables development credentials for loopback clients. Other modes require RS256 issuer, audience and JWKS configuration. The UI does not include a production sign-in flow. Generated database credentials are privileged at connection time. Local transactions switch to restricted roles. Production requires independent login roles, managed secrets, encrypted transport, a trusted identity flow, per-tenant quotas, monitoring and backup retention controls.

The in-process limiter permits 300 writes per minute shared by local clients. Input errors omit raw values. Keep data synthetic. Neither telemetry nor third-party inference is required. Do not expose the local service or use personal identifiers. No domain, hosting or distribution license has been obtained.
