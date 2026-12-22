# Security control catalog

For every surface, identify applicable controls, actual enforcement, evidence, counterevidence, method and uncertainty. This catalog is a required coverage baseline, not a guarantee or an exhaustive list of attacks. Map to the project's stack and current OWASP ASVS requirements when useful; cite a specific version/identifier only after verifying it.

## ADMIN - Administrative authorization

- Enumerate admin pages and the API routes, server actions, GraphQL operations, RPCs, exports, downloads and background operations that power them.
- Trace server-side identity validation and deny-by-default role/permission checks at each sensitive action. A frontend guard, obscured URL, robots exclusion, CORS rule or middleware path matcher alone does not establish authorization.
- Check unauthenticated, normal-user, wrong-tenant admin and disabled/revoked access. Cover alternate methods, route variants and equivalent endpoints actually present in source.
- Inspect role provisioning, invitation and first-admin bootstrap. Clients must not set `role`, `is_admin`, tenant membership or entitlements through self-editable profiles, body parameters or unvalidated claims.
- Identify whether admin authority is global, organization-scoped or resource-scoped. Do not assume an administrator should see every tenant.
- Assess MFA/step-up authentication and recent-auth checks for high-impact administrative actions, session revocation and auditable privilege changes.

## SECRET - Secrets and public exposure

- Inventory private provider keys, database passwords/connection strings, signing secrets, service-role credentials, OAuth client secrets, webhook secrets and CI/deployment credentials.
- Trace which values reach browser/mobile bundles, serialized HTML/page data, client env prefixes, source maps, downloadable config, logs, errors, caches and public artifacts. Inspect existing build output when available; do not run untrusted builds merely to create it.
- Inspect tracked configuration and examples with redacted output. Never run broad searches that print complete matching secret lines. Historical repository scanning is a separately scoped extension.
- Distinguish intentional publishable API keys from private credentials. Assess scope/restrictions, data policies and actual reachable access rather than treating an opaque string or public provider URL as a leak.
- Review least privilege, secret management, environment separation, expiry/rotation and CI access. A value being stored in an env file does not prove it stays server-side.
- If a secret is exposed, describe its location and authority without reproducing the value. Treat removal from current source and invalidation/rotation as distinct remediation steps.

## DB - Database administration and isolation

- Map human admin, application runtime, migration, backup and customer identities separately. Check explicit grants, role inheritance, network boundaries, TLS, admin console access and credential distribution.
- Inspect schema/table/view/function permissions and default privileges. Broad runtime superuser, ownership or bypass authority needs an evidenced justification and compensating boundaries.
- For every customer-facing resource, trace resource ownership and tenant scoping in server queries and/or database policies for SELECT, INSERT, UPDATE and DELETE. Include bulk operations, exports, nested resources, search and indirect lookups.
- For RLS-based systems, inspect exposed schemas, enabled policies, applicable DB roles, policy combinations and checks on both existing and proposed rows. Ensure clients cannot change owner/tenant fields to escape isolation.
- Evaluate effective policy semantics, including implicit checks supplied by the database: do not claim a missing literal `WITH CHECK` is automatically vulnerable. Verify behavior against the actual engine/version.
- Inspect views and privileged functions for bypasses, caller permissions and safe object resolution. Database owners, superusers and bypass roles can behave differently from customer identities.
- For Supabase, classify publishable/legacy anon keys separately from secret/service-role keys. Review Data API grants and RLS together; service-role/secret credentials must not be shipped to clients. User-editable metadata must not grant admin authority. Inspect storage and Realtime policies separately rather than assuming table RLS covers everything.
- Check SQL injection through untrusted values and dynamic identifiers, raw queries, filter expressions and privileged RPC parameters. Parameterization must cover the real query construction.
- Review backup/export access and retention, encryption/key access and restoration controls when evidence is available. Configuration alone does not prove successful recovery.

## ACCOUNT - Authentication and customer accounts

- Identify local-password, delegated identity, OAuth/OIDC, passwordless and service identity paths; assess only applicable controls.
- For stored passwords, inspect the provider/framework's approved password hashing and reset flow. Never require custom password storage when a trusted provider owns it; never log raw passwords.
- Review registration, email verification, login throttling, credential stuffing protections, enumeration and MFA according to account sensitivity. Missing CAPTCHA alone is not proof of exploitable login weakness.
- Review reset/recovery tokens, expiration, single use, secure delivery, post-reset session behavior, email changes and recovery bypasses. Inspect account linking and OAuth redirect/state/PKCE handling where applicable.
- Inspect server-side token verification, signature/issuer/audience/expiry validation and session trust. Merely decoding a JWT or reading a client cookie does not verify identity.
- Inspect cookie Secure/HttpOnly/SameSite settings according to flow, CSRF defenses, session fixation/rotation, logout and privilege-change revocation, refresh tokens and cross-user cache isolation. For browser token storage, state the actual threat model instead of making universal cookie/local-storage claims.
- Attempted authorization must cover one customer's ability to read, modify, delete or export another customer's data. Include sequential/random IDs, nested resources, files, invoices, notifications and private profile fields.
- Review mass assignment, account deletion, invitations, organization switching, field-level response filtering and privilege changes. Record expected behavior of suspended/deleted users and tokens still in circulation.

## APP - APIs, storage and application boundaries

- Inspect input validation, unsafe deserialization, command/code/template injection, reflected/stored XSS, file upload/download traversal and SSRF along concrete reachable paths.
- Check file storage privacy, object ownership, signed URL scope/expiry, public bucket exposure, content handling and authorization before URL issuance.
- Review CORS/CSRF as distinct controls, HTTPS enforcement, HSTS applicability, framing/CSP policy, sensitive caching and error/data leakage. Missing headers are contextual hardening gaps unless an exploitable impact is supported.
- Review webhooks, billing and integrations: authenticity, replay protection, idempotency, server-validated prices/entitlements and least-privilege keys. Never treat a client subscription flag as authority.
- Identify costly/abusable endpoints and actual rate/quota controls. Avoid load testing as part of source review.

## DELIVERY - Dependencies and deployment

- Inspect manifests/lockfiles, supported runtime versions and dependency advisory applicability. Record advisory source, lookup date, vulnerable version range and whether the relevant code is reachable. Outdated is not synonymous with exploitable.
- Inspect debug endpoints, public staging deployments, test credentials, exposed admin tooling, CI token scope and secret access from untrusted contributions.
- Review production environment separation, audit logging, alerting and incident response configuration available in scope. Never infer enabled monitoring from an unused config example.
- Treat unavailable deployment, provider IAM, network or live customer-account evidence as unverified, even if source checks pass.

## Primary documentation

Consult current docs for the target versions during an audit; do not copy all recommendations blindly.

- [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [Supabase API keys](https://supabase.com/docs/guides/getting-started/api-keys)
- [Supabase Data API security](https://supabase.com/docs/guides/api/securing-your-api)
- [Supabase RLS](https://supabase.com/docs/guides/database/postgres/row-level-security)
- [PostgreSQL row security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
