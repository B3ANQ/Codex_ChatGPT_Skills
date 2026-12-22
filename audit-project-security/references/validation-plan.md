# Validation plan

## Scope and method

A source audit is read-only and offline under the security plugin's permissions. Do not silently add network traffic, brute force, load, account recovery emails, migrations, live writes or production exploit attempts.

For separately requested live verification, bind the exact project, environment and allowed operations. Prefer a local/disposable environment or staging with synthetic data. Use the user's existing authorization rather than asking again for already-authorized checks. Resolve only missing scope or operations that would affect real users/data. Continue source analysis while access is missing.

For read-only provider metadata inspection, query configuration/catalogs rather than customer records. A privileged metadata connection is not an end-user access-control test. For a route that can send email, create charges or alter data, a request to check authorization can itself have effects; use safe fixtures or a controlled test boundary first.

## Resource/action matrix

Derive concrete rows from the actual application. These examples are starting expectations, not a claim about the project's requirements.

| Resource / action | Anonymous | Customer A | Customer B | Authorized admin | Wrong-tenant admin | Revoked identity |
| --- | --- | --- | --- | --- | --- | --- |
| Public content | Per policy | Per policy | Per policy | Per policy | Per policy | Per policy |
| A's private profile/read | Deny | Allow allowed fields | Deny | Only if policy permits | Deny | Deny |
| A's private record/update | Deny | Only allowed fields | Deny | Only if policy permits | Deny | Deny |
| Admin API / privileged action | Deny | Deny | Deny | Allow within scope | Deny | Deny |
| Set own admin flag or tenant | Deny | Deny unless controlled workflow | Deny unless controlled workflow | Controlled provisioning only | Deny | Deny |
| Direct DB administrative login | Deny | Deny | Deny | Named DB operators only | Deny | Deny |
| Private download/export | Deny | Only own authorized scope | Only own authorized scope | Per policy | Deny | Deny |

An application admin role is not automatically a database operator. Add service identities and actions based on the architecture. A customer B row refers to a distinct user; multi-tenant checks also need a distinct organization. Test both cross-user and cross-organization boundaries where applicable.

## Focused cases

1. Request the actual admin API/action directly without loading the admin page. Repeat as anonymous, ordinary customer and wrong-scope admin, alongside a legitimately authorized positive control.
2. Replace the resource identifier with one belonging to the other test customer/tenant. Cover read/list/search/export, update/delete, nested relationships and bulk routes that exist. Use synthetic records, not another real customer's data.
3. Try to submit protected fields such as role, owner or tenant in a controlled request. Check stored values and response filtering, not only UI controls.
4. Review the browser-exposed artifacts for classified secrets using redacted evidence. A public key alone does not demonstrate data exposure. Use an appropriately scoped identity to establish what it can access.
5. For RLS, validate SELECT/INSERT/UPDATE/DELETE under the applicable customer role and claims, including changing owner/tenant on a proposed row. Do not test solely as a database owner, bypass role or service key.
6. Assess reset/session/revocation properties against controlled accounts and actual provider semantics. Record whether already-issued tokens remain effective; absence of a user row does not alone demonstrate session revocation.
7. Check sensitive caching and personalized output with two identities, including responses produced after switching users/organizations.

Execute only applicable cases within scope. The fact that a request returns 401/403/404 is supporting evidence, not proof by itself. A 200 response may be a login page or harmless empty body; inspect data returned, operation performed, identity and side effects. An error after a write does not prove access was denied before the write.

## Evidence receipt

Record each executed check's environment, revision, synthetic identity role, resource/action, method, expected decision, observed decision, redacted result and timestamp. Record every suggested-but-unexecuted check explicitly as unexecuted.

Use a disposable workspace for authorized local reproductions and keep the target untouched. Prefer the actual enforcement code over a reimplementation. If a mock replaces the auth/database control being assessed, its success cannot validate that control. A transaction rollback is not protection from external side effects such as emails, object storage changes or webhooks.

## Missing evidence

Unavailable test accounts, a disconnected provider, missing migrations or absent deployment configuration leave the relevant controls `needs_validation` or `blocked`. Record the missing input and the smallest next useful check. Do not mark the entire system safe, and do not invent an exploit simply because runtime evidence is missing.
