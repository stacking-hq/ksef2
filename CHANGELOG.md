## Unreleased

### Changed

- Refresh the bundled OpenAPI specification for KSeF API 2.11.0 (build
  20261218.1). Token validity now runs to the end of the day: `valid_from` may
  fall at most until the end of the 60th day after generation starts, and
  `valid_to` until the end of the 365th day after `valid_from`; the default is
  the end of the 90th day after `valid_from`. The `generate()` docstrings and
  the token guides describe this.

## v1.4.0 (2026-12-11)

### Added

- Add `auth.internal_ids` to create, list and rename the internal identifiers
  of a NIP context, and the raw `auth.raw.internal_ids` endpoints.
- Add `auth.tokens.get_limits()`, which returns the context's token quota as
  `TokenQuota`.
- Restrict certificates to one context: `get_enrollment_data()` accepts
  `context_identifier` and returns the `OU` value as `organizational_unit_name`,
  `certificates.list()` filters by `context_identifier`, and `CertificateInfo`
  reports the context a certificate is restricted to.
- Accept token validity dates and expose approval, activation, expiry, and
  failure information. Token handles wait until KSeF reports the token active.
- Support the authentication and token revision 2 endpoints in the sync and
  async raw clients. Use `generate_token_rev2()` to set the validity window and
  `token_status_rev2()` to check whether approval is needed.
- Add token approval, TEST approval expiry, context token limits, and the EU
  entity permission `collective_identifier_manage`.
- Map KSeF codes `25012`–`25016` and `27001`–`27003`. Code `27003` raises
  `KSeFNotFoundError`.
- Export `InvoiceRow` and `InvoiceOrderLine` from `ksef2.fa3` for direct
  construction and validated reconstruction.

### Changed

- Update the bundled OpenAPI specification to KSeF API 2.11.0. The raw
  `spec.InternalId` model now describes an internal identifier record (`id`,
  `name`, `dateCreated`) instead of a constrained string, following the
  specification.
- Use revision 2 for high-level authentication status, authentication session
  listing, and token generation, listing, and status. The raw revision 1
  methods remain available.
- **Behavior change:** `InvoiceRow` and `InvoiceOrderLine` are now frozen and
  reject unknown constructor fields. Assigning or deleting a field raises
  Pydantic `ValidationError`; unknown constructor fields raise
  `KSeFValidationError`. Rebuild lines from their original source inputs to edit
  amounts. English and Polish migration examples cover reconstruction.
  Pydantic's unchecked `model_copy(update=...)` and `model_construct()` remain
  intended only for trusted data.

### Fixed

- Accept a generated revision 2 token that does not match the format KSeF 2.11
  documents, so the one-time token is not lost to a client-side check.
- Raise SDK encryption errors for non-RSA certificates in all interpreter modes.
- Raise SDK export failures from legacy sync and async export waits, and reject
  completed export responses that omit the package.
- Remove the domain-to-core import cycle by sharing input errors independently
  of domain models, preserving existing exception imports and class identity.
- Record the published 1.3.0 compatibility baseline.

## v1.3.0 (2026-10-30)

### Added

- Add optional plain-text `footer_text` and `watermark_text` to HTML and PDF
  renderers, shared by sync and async applications. Defaults remain unchanged.
- Document the `ksef2[pdf]` installation extra in English and Polish quickstarts.

### Fixed

- Parse existing FA(3) invoices without draft business rules, with opt-in XSD
  validation. Render ZAL advances independently of their order value and allow zero
  quantity on KOR after-correction rows when building drafts.
- Preserve declared order values without requiring equality with supplied lines.
- Detect unsupported FA(2) XML explicitly and provide actionable parse/render
  hints with structured field, schema, namespace and local-rule context.
- Reduce verification QR spacing so it stays on the preceding PDF page when
  the code and assigned number fit.
- Record the published 1.2.0 compatibility baseline.

## v1.2.0 (2026-10-29)

### Changed

- Update the bundled OpenAPI specification to KSeF API 2.9.0.
- Improve Polish documentation and add offline modes and certificate types to
  the glossary.

### Fixed

- Reject unknown nested FA(3) draft fields instead of silently ignoring them.
- Preserve FA(3) validation errors when KSeF returns no structured details.
- Record the published 1.1.0 compatibility baseline and refresh installed
  package metadata during legacy compatibility checks.

## v1.1.0 (2026-10-26)

### Added

- Add `ksef2.certificate_stores` with sync and async signing-certificate store
  protocols, `SigningCertificate` records and in-memory adapters, plus
  `KSeFCertificateStore*` errors. Additive and optional; existing XAdES, profile and
  encryption-certificate store APIs are unchanged.
- Add `authentication.with_stored_certificate()` on sync and async clients to
  authenticate with a certificate loaded from a signing-certificate store.
  Reject wrong-environment, Offline and mismatched records before contacting
  KSeF. Document storing issued certificates and writing custom store adapters.
- Add `FilesystemSigningCertificateStore` and `AsyncFilesystemSigningCertificateStore`:
  one password-encrypted record per certificate, atomic publication, owner-only
  files on POSIX, and metadata listing without unlocking keys.

### Fixed

- Correct the certificate enrollment guide: `enroll(csr=...)` takes a Base64-encoded
  DER CSR, not PEM text.
- Resolve XSLT code descriptions offline with bundled official country, tax-office,
  tax-office ex-WUS, tax-office-head, and currency lists when
  `enable_code_lookups=True`. Keep network access and writes blocked, and include
  unresolved URIs in `KSeFInvoiceRenderingError` messages and details (#324).
- Preserve the Base64 certificate text returned by `auth.certificates.retrieve()`
  instead of decoding DER bytes as UTF-8 (#323). Generate all OpenAPI byte fields
  as strings so certificates, hashes, and encrypted data retain their wire values.
- Include offending field paths and validation messages in
  `KSeFResponseValidationError.details` for individual and list responses, and
  preserve the original Pydantic validation error.

## v1.0.0 (2026-10-26)

### Fixed

- Fix English and Polish documentation examples for limits, authentication,
  token activation, imports, async entry points, certificate file paths, and
  sample identifiers. Document client and session concurrency boundaries.
- Add safe filename/path hints for PEM, PKCS#12, and XML content inputs. Existing
  PEM string paths retain their 1.x deprecation behavior.
- Report synchronous `close()` misuse on async clients and sessions with
  `KSeFArgumentError` and guidance to use `await ...aclose()` or `async with`.
- Enable full jitter for retry backoff through `RetryConfig.jitter`, including
  HTTP retries during polling. `jitter=False` keeps deterministic backoff;
  `Retry-After` values and their existing ceiling remain unchanged.

- Wrap invalid non-builder public model and request-conversion inputs in the
  SDK validation-error hierarchy, preserving the Pydantic cause and naming the
  public parameter. Validate KSeF invoice-number filters at construction,
  including both current and legacy formats.
- Reject invalid PESEL checksums and PESEL/NIP formats in permission grants, mismatched
  identifier types, empty permission lists, empty revoke IDs, and empty KSeF
  token credentials before HTTP requests. Person and entity grants accept
  snake_case strings or permission enums; PascalCase permissions suggest the
  corresponding snake_case value.
- Completed exports with zero invoices return immediately from deprecated polling
  helpers. Both `export().wait()` and `export().download(path)` return empty
  metadata and invoice lists for these packages without opening an archive.
- In-memory export downloads verify encrypted and plaintext sizes and SHA-256
  hashes using the same checks as downloads to disk.
- Require an explicit FA(3) partial-payment status before building payment entries,
  correct both builder guides, and report invalid builder fields as
  `KSeFValidationError` with the original validation error as the cause. Builder
  amount, quantity, price, and exchange-rate hints now accept floats and numeric
  strings, matching runtime decimal conversion.

- Restore deprecated `ksef2.clients.*` submodule imports throughout 1.x.

ksef2 1.0.0 is being prepared as the first stable release. It targets KSeF
OpenAPI 2.8.1 and starts the 1.x compatibility contract. Collective-identifier
invoice queries change because KSeF replaced the endpoint. Old SDK import paths
and method names remain functional throughout 1.x (#171). Read
[Breaking changes](#breaking-changes) and [Deprecated](#deprecated) before upgrading.

### Highlights

- `ExportJob.download(Path)` decrypts export parts to disk with per-part size and
  hash verification, and `ExportedInvoices.from_path()` reads ZIP and TarGz
  archives without loading the whole archive into memory (#305). Both accept
  any `os.PathLike` and reject `str`/`bytes` with `KSeFArgumentError`.

- Offline validation rejects invoice metadata ranges longer than 100 days, documents
  metadata page-size bounds, checks invoice sizes before sending or batch
  encryption, computes batch part counts before encryption, validates signing
  certificates and transport configuration, and defaults FA(3) XML serialization
  to compact output (#299). PDF exports reject malformed roots and KSeF numbers,
  and the token example stops before a placeholder can be sent.

- Public input handling follows one rule: `bytes` and `str` are content, while
  `Path` is a file. Batch preparation catches strings that name existing files,
  FA(3) parsing accepts XML text with declarations, and PEM helpers warn when
  legacy string paths are used (#297, #304).

- The documented import paths (`ksef2`, `ksef2.clients`, `ksef2.models`,
  `ksef2.fa3`, `ksef2.xades`, `ksef2.logging`, `ksef2.profiles`,
  `ksef2.renderers`, `ksef2.raw`,
  `ksef2.raw.mappers`, and the new `ksef2.testdata`) are the compatibility
  contract for the whole 1.x line. The rule is simple: a module path with no
  underscore is public, and anything with an underscore is private and may change
  in any release. See the
  [public API contract](https://docs.stacking.me/sdk/reference/public-api/)
  and the [1.0.0 release notes](https://docs.stacking.me/sdk/reference/release-notes-1-0-0/).
- `model_dump()` and `model_dump_json()` redact secrets by default and are not a
  persistence format. Use `to_dict()` / `to_json()` / `from_dict()` on resume
  states and `to_sensitive_dict()` to persist.
- The invoice and admin workflows have their final 1.x shape: operations that
  start asynchronous KSeF work return a handle with `.wait()`, every collection
  returns one `Pager`, and access tokens refresh automatically (#162, #163, #165).
  See the [1.0.0 release notes](https://docs.stacking.me/sdk/reference/release-notes-1-0-0/)
  for a before/after.
- KSeF errors come from one pipeline with one message format, carry `ksef_code`,
  `trace_id` and `details`, and say what to do next in `hint` (#167).
- Public Pydantic model validation and invoice-builder validation raise SDK
  exceptions; HTTP 403 raises `KSeFPermissionDeniedError`, separate from
  `KSeFAuthError`; terminal operation failures share `KSeFOperationFailedError`
  (#296).
- Deprecations are visible to type checkers and IDEs (PEP 702 `@deprecated`) and
  remain functional through the 1.x line. Removal is a 2.0 decision (#171).
- Polling helpers continue through retryable server, rate-limit and transport
  errors until their timeout. Invoice sends and refresh-token requests retry
  only after an explicit `429`; ambiguous transport failures are not retried.
  Connect failures are reported as non-ambiguous and lost invoice responses
  include a recovery hint (#300).

### Fixed

- **FA(3) builder (#293, #304).** Emit summary amounts for VAT buckets with
  rows even when rounding or correction arithmetic produces zero, validate
  foreign-currency VAT exchange rates, and document rounding, corrections, and
  large-invoice performance. #304 parser string handling remains in #297; the
  missing corrected-invoice error remains in #296.

### Breaking changes

- **Explicit client environments and URL alignment (#294, #295).** `Client`,
  `AsyncClient`, and `InvoicePDFExporter` now require an environment. Pass an
  `Environment` or a case-insensitive name such as `"test"`. A supplied
  `http_client` with no `base_url` inherits the selected environment URL; a
  conflicting URL raises `KSeFArgumentError` during construction. This prevents
  environment guards and network routing from disagreeing.

- **Collective-identifier invoice queries (#128).** KSeF API 2.8.1 replaced
  `GET /collective-identifiers/{collectiveIdentifierNumber}/invoices` with
  `POST /collective-identifiers/invoices`, which takes up to 10 identifiers in
  the body. The old call is removed, not deprecated. Migration is mechanical:

  ```python
  # before (0.22.x)
  page = auth.collective_identifiers.list_invoices(collective_identifier_number=cid)
  everything = auth.collective_identifiers.list_all_invoices(
      collective_identifier_number=cid
  )

  # after (1.0.0)
  for invoice in auth.collective_identifiers.list_invoices(
      collective_identifier_numbers=[cid]
  ):
      ...
  ```

  `list_invoices` now returns a `Pager` (iterate items, `.pages()`, `.first_page()`)
  and no longer takes `continuation_token`; `list_all_invoices` remains as a
  deprecated alias that still returns pages (#163). The high-level client
  validates 1 to 10 identifiers before sending. The raw
  endpoint takes a request body instead of a path parameter:

  ```python
  from ksef2.raw import spec

  # before (0.22.x)
  auth.raw.collective_identifiers.list_invoices(cid)

  # after (1.0.0)
  auth.raw.collective_identifiers.list_invoices(
      spec.CollectiveIdentifierInvoicesQueryRequest(collectiveIdentifierNumbers=[cid])
  )
  ```

### Deprecated

- Keep the former `ksef2.core`, `domain`, `infra` and `services` imports,
  including submodules, as deprecated aliases throughout 1.x (#171). The first
  import loads the canonical package tree and warns once per package family.
- Keep deprecated call names, including invoice send/wait/UPO, metadata search,
  download and export aliases, through 1.x. Removal is a 2.0 decision and may
  happen no earlier than 2.0.0, replacing the former 1.10.0 removal schedule.
- Add English and Polish migration examples for legacy imports and workflows.

- **Former implementation imports (#153, #171).** Implementations moved to
  private `_`-prefixed paths. The old paths remain as deprecated aliases
  throughout 1.x, warning with the public replacement. #171 supplies those aliases
  and the migration examples. Use documented public modules rather than the private paths
  in the table below for new code.

  | Old import | Private implementation |
  | --- | --- |
  | `ksef2.core` | `ksef2._core` |
  | `ksef2.domain` | `ksef2._domain` |
  | `ksef2.infra` | `ksef2._infra` |
  | `ksef2.endpoints` | `ksef2._endpoints` |
  | `ksef2.services` | `ksef2._services` |
  | `ksef2.clients.<module>` (`base`, `auth`, `online`, `async_*`, ...) | `ksef2._clients.<module>` (`ksef2.clients` stays the public facade with the same `__all__`) |
  | `ksef2.config` | `ksef2._config` (names stay exported from `ksef2`) |
  | `ksef2._logging` | `ksef2.logging` (`configure_logging`) |
  | `ksef2.raw.facade`, `ksef2.raw.async_facade` | `ksef2.raw._facade`, `ksef2.raw._async_facade` (names stay exported from `ksef2.raw`) |

  If you imported something from an old path, import it from the public module
  instead (see [Added](#added) for names newly exported from `ksef2.models`).

Old SDK imports and method names remain functional through 1.x. Replaced
methods keep their old behavior and return type and carry deprecation warnings.
Removal is a 2.0 decision (#171), including APIs deprecated in 0.19.0. See the
[deprecated APIs table](https://docs.stacking.me/sdk/reference/public-api/#deprecated-apis)
on the public API page for every alias and its replacement.

- The invoice, batch and export workflows (#162): `send_invoice_and_wait`,
  `wait_for_invoice_ready`, the `auth.batch.*` `prepare_batch` / `submit_batch` /
  `wait_for_completion` family, `query_metadata` / `all_metadata` /
  `wait_for_invoices`, `download_invoice`, `schedule_export` /
  `wait_for_export_package` / `fetch_package` and related names.
  `auth.resume_online_session()` and `auth.resume_batch_session()` give way to
  `online_session(state=...)` and `batch_session(state=...)`.
- The token, certificate, PEPPOL, session, collective-identifier and permission
  `query` / `all` / `list_page` / `query_*` methods give way to `list()` /
  `list_*()` (#163).
- `InvoicesClient` and `AsyncInvoicesClient` imported from `ksef2.clients`; use
  `auth.invoices` (#163).
- The 0.19.0 deprecations (`Client.authenticated()`, `get_state()`,
  `*SessionState` aliases, `dump_state()` / `model_dump_sensitive()` /
  `from_state()`, `BatchSessionClient.access_token`, `from_encoded(access_token=...)`,
  the stored `access_token` key) and the legacy `auth_timeout` profile key
  (#150, #162).

### Added

- SDK events use the standard `ksef2` logger and remain silent unless the
  application configures logging. `ksef2.logging.configure_logging()` opts in
  to the SDK console or JSON renderer. SDK events use standard logging levels
  and do not include tokens, cryptographic keys or presigned URLs (#301).
- `ksef2.renderers` is the public path for XSLT and PDF rendering. PDF use
  requires `ksef2[pdf]`; `InvoicePDFExporter` raises an actionable `ImportError`
  on first use when that extra is absent. `InvoiceBuilder` is the canonical
  `ksef2.fa3` name; `FA3InvoiceBuilder` remains a deprecated alias with removal
  no earlier than 2.0.0 (#302).

- `PreparedBatch.to_sensitive_dict()` and `to_sensitive_json()` export a prepared
  batch in full, including encrypted parts as URL-safe Base64 with `=` padding
  and the AES material. Save the output in protected storage and restore it with
  `PreparedBatch.from_sensitive_json()` for upload recovery after a restart.
  The JSON-only envelope is `{"version": "1", "payload": {...}}`; dictionary export
  uses the same shape and has a matching `from_sensitive_dict()` reader. Readers
  reject unsupported or missing versions, unversioned development exports and
  unknown fields with sanitized `ValueError` messages. Readers in 1.x
  retain support for released persistence versions. Incompatible formats require
  a new version and a documented migration. Every
  persisted state (`format_version`) and this envelope now write the version as a
  dotted string such as `"1"`. Readers accept any version with major `1`, such as
  `"1.2"` or `"1.0.1"`, and still read the integer `1` that earlier releases wrote;
  `true`, `1.0` and malformed strings are rejected. Pagination cursors keep
  their integer `v`. A minor or patch version never adds or changes fields, so an
  earlier 1.x reader can read it; additions that older readers cannot ignore
  take a new major version.
  Generic model dumps and repr still hide payload bytes and keys (#270).
- Save and resume every handle KSeF finishes asynchronously. `resume_state()` on a
  `GeneratedToken`, `CertificateEnrollment`, `PermissionOperation` or
  `InvoiceSubmission` returns a versioned state model with `to_dict()`,
  `to_json()`, `from_dict()` and `from_json()`, and
  `auth.tokens.generation(state)`, `auth.certificates.enrollment(state)`,
  `auth.permissions.operation(state)` or `session.submission(state=...)` builds the
  handle again after a restart, so a background worker can keep
  waiting without holding the client that started the operation. A resumed handle
  polls the saved reference number and does not invent data: the one-time token
  never appears in `GeneratedTokenResumeState`, in any of its exports or in `repr()`,
  so a resumed token has no `token`, and a resumed enrollment has no `timestamp`.
  `InvoiceSubmissionResumeState` also keeps the session reference, and
  `submission(state=...)` rejects a state from another session, or a call that
  passes both a reference and a state, with `KSeFArgumentError` (#266).

- Restore a finished invoice export from plain archive bytes with
  `ExportedInvoices.from_archive(archive, compression="zip")`. Use `"tar_gz"`
  for TarGz archives. Persist `ExportedInvoices.archive` directly; metadata is
  read lazily from `_metadata.json`, and no package status or download URLs are
  persisted. Invoice iteration and safe extraction work for both formats, and
  async `wait()` returns the same result type (#276).

- Authenticate with `with_xades(nip=..., credentials=XAdESCredentials...)`.
  `XAdESCredentials.from_pem`, `.from_der` and `.from_pkcs12` load certificate,
  private-key or archive bytes with an optional password. The holder stores loaded
  cryptography objects, retains no password or input bytes, and hides both objects
  in `repr()`. It has no Pydantic schema or JSON serialization API. Construction
  rejects unsupported keys and mismatched certificate/key pairs once, before any
  request. Authentication and signing reuse the loaded objects without private-key
  serialization or reparsing. The existing `cert=`/`private_key=` form is unchanged.
  Passing both forms or neither raises `KSeFArgumentError` (#267, #277).

- Read complete invoice search responses with `responses()` and `first_response()`,
  including the permanent-storage checkpoint on empty pages. Correct the English
  and Polish incremental-sync examples (#258).

- Download a UPO after a restart from a stored session reference with
  `auth.invoice_sessions.download_upo()`, selecting it by invoice reference,
  KSeF number or session UPO reference. No open session is needed, and a UPO
  KSeF has not issued raises `KSeFNotReadyError` (#172).
- Resume a failed batch upload with
  `auth.batch_session(state=..., prepared_batch=...)`. `KSeFBatchUploadError` keeps
  the exact prepared payload and returns it from `recovery_prepared_batch()`, so a
  batch prepared inside `submit(invoices)` recovers too. A payload that no longer
  matches the session is rejected before anything is uploaded, and part bytes plus
  encryption material stay out of repr and model dumps (#256).

- Handles with `.wait()` for operations KSeF finishes asynchronously, each exposing
  the fields of the response it replaces: `InvoiceSubmission` from
  `session.send_invoice(xml)` (also `get_status()`, `download_upo()`), `ExportJob`,
  `GeneratedToken` from `tokens.generate()`, `PermissionOperation` from
  `permissions.grant_*()` / `revoke()`, `CertificateEnrollment` from
  `certificates.enroll()`, and the generic `OperationHandle` (#162, #163).
- `auth.invoices.search(filters)`, returning a `Pager`; `auth.invoices.download(ksef_number)`;
  and `auth.invoices.export(filters)`, whose `ExportJob.wait()` returns
  `ExportedInvoices` (`.invoices()`, `.metadata`, `.archive`, `.save()`) (#162).
- `auth.batch.prepare()` and `auth.batch.submit()`, which opens, uploads and closes
  the batch and returns the closed `BatchSessionClient` (#162).
- One `Pager` for every collection (tokens, certificates, PEPPOL, sessions,
  collective identifiers and all `permissions.list_*()`): iterate items, `.pages()`,
  `.first_page()` (#162, #163).
- Resume through the method that starts the work, with `state=` (the resume-state
  object or its JSON): `auth.online_session(state=...)`,
  `auth.batch_session(state=...)`, `auth.invoices.export(state=...)`. Exports are
  resumable through `ExportJob.resume_state()` and the new `ExportResumeState`, and
  `session.submission(reference_number)` returns the handle for an invoice sent
  earlier (#162).
- Automatic access-token refresh: shortly before expiry and once after a 401, shared
  by concurrent requests. Disable with `TransportConfig(auto_refresh_tokens=False)`
  (#165).
- New exceptions: `KSeFArgumentError`, `KSeFAuthenticationExpiredError`,
  `KSeFExportFailedError`, `KSeFOnlineSessionTimeoutError`,
  `KSeFPermissionOperationFailedError`, `KSeFPermissionOperationTimeoutError`,
  `KSeFCertificateEnrollmentFailedError` and
  `KSeFCertificateEnrollmentTimeoutError` (#162, #163, #165).
- Narrower exception classes, so callers can catch what they mean instead of
  checking `ksef_code`: `KSeFNotFoundError` (KSeF codes 21164, 21173, 21175, 25005,
  25008 and 71001), `KSeFServerError` (21184), `KSeFResponseValidationError`,
  `KSeFProfileConfigError`, `KSeFSessionFailedError` and
  `KSeFTokenActivationFailedError`. Codes 21301, 21304 and 21308 raise
  `KSeFAuthError` even on HTTP 400. Every polling timeout derives from
  `KSeFPollingTimeoutError`, which exposes `timeout`. All of them subclass the
  classes callers already catch (#273).
- `tokens.get_status()`, `sessions.terminate(reference_number)` and
  `permissions.revoke()` (#163).
- `KSeFApiError.ksef_code` (the raw KSeF code, also for codes the SDK does not
  list), `trace_id` and `details`; `KSeFException.hint`, which says what to do next;
  and `KSeFNotReadyError` for KSeF codes 21165 and 21178 (#167).
- Explicit processing waits through `wait(timeout=..., poll_interval=...)`;
  `download_upo()` never polls (#169).
- Problem Details responses by default, including trace IDs for HTTP 400 and
  429. Set `TransportConfig(error_format="legacy")` for the older response
  format; HTTP 401, 403 and 410 always use Problem Details (#169, #175).
- `RetryConfig.max_retry_after`, defaulting to 120 seconds. Retry-After values
  within this ceiling are honored even above `max_delay`; larger values fail
  immediately with `KSeFRateLimitError` so the caller can reschedule (#178).
- `Retry-After` is read in its HTTP-date form as well as in seconds, in errors and
  in the retry middleware (#167).
- `ksef2.testdata` with `generate_nip()` and `generate_pesel()` for TEST-environment
  data (#148).
- `CertUsageEnum` is exported from `ksef2.models` (#148).
- 21 new `ksef2.models` exports, so code that imported them from internal paths has
  a public home (#153): `ContextIdentifierTypeEnum`, `CertificateStatusEnum`,
  `CertificateTypeEnum`, `RevocationReasonEnum`,
  `validate_certificate_serial_number`, `AuthorizationPermissionTypeEnum`,
  `AuthorizationSubjectIdentifierTypeEnum`, `EntityPermissionTypeEnum`,
  `EuEntityAdminContextIdentifierTypeEnum`, `EuEntityPermissionTypeEnum`,
  `IndirectPermissionTypeEnum`, `IndirectTargetIdentifierTypeEnum`,
  `SubunitIdentifierTypeEnum`, `AuthContextIdentifierTypeEnum`,
  `IdentifierTypeEnum` (the TEST-data one: `nip`, `pesel`, `fingerprint`,
  `system`), `PermissionTypeEnum`, `SubjectTypeEnum`,
  `TokenAuthorIdentifierTypeEnum`, `TokenPermissionEnum`, `TokenStatusEnum` and
  `CurrencyCodes`.
- Python 3.14 support: tested in CI and smoke-tested on the built wheel on 3.12,
  3.13 and 3.14 (#146).
- PyPI project URLs and classifiers, including
  `Development Status :: 5 - Production/Stable` (#146).
- `ProfileConfig` accepts the flat `auth_timeout` key written by ksef2-cli 0.0.2,
  maps it to `max_poll_attempts` and warns, instead of silently using the 60-second
  default (#150).
- `typing-extensions` is now a direct dependency, for `@deprecated` (#150).
- Page any collection one cursor at a time with `pager.page(cursor)`, which returns
  a `Page` holding `items` and `next_cursor`. A cursor is opaque, versioned SDK
  state, so a job that stops, restarts, or hands work to another process continues
  with the next request instead of replaying the pages it already read. Every
  `Pager`-returning collection answers `page()`, and `pages()` plus iteration follow
  the same cursor chain. An invoice search cursor carries the filters, parameters
  and truncation boundary of the page it resumes, so a search continues across KSeF
  truncation after a restart, and records which search issued it. A cursor from
  another collection, from a different search, or one this SDK cannot read,
  raises `KSeFArgumentError` before any request is sent, without echoing the
  cursor back. Resume a search cursor on a search built with the same filters,
  page size and sort order. An explicit `date_to` must match the original end
  date; an omitted default uses the bound saved in the cursor. The cursor shows those filters in readable form,
  so keep it out of logs and URLs. A truncated page that cannot advance is still
  returned with its invoices, and resuming its cursor raises
  `KSeFMetadataPaginationError` without sending a request (#265).

### Changed

- Deprecation policy: old imports and methods remain functional through 1.x;
  removal is a 2.0 decision (#171). This supersedes the earlier 1.10.0 plan.
- `session.send_invoice()` keeps its name but now returns an `InvoiceSubmission`
  handle (#162).
- Argument errors from `batch_session()`, `online_session()` and `export()` are
  now `KSeFArgumentError`, which subclasses `KSeFValidationError` (and
  `TypeError`), so existing handlers still catch them (#162).
- `PermissionOperation.wait()` raises `KSeFPermissionOperationFailedError` when
  KSeF rejects a grant, for example with status 440 on TEST (#163).

- API error messages have one format: `KSeF rejected <METHOD path> (HTTP ..., KSeF
  code ...): <description>`, followed by `Details`, `Trace ID` and `Hint` lines. The
  response body is no longer dumped into the message; it stays on `e.response`.
  Messages are for people: branch on the exception class or `ksef_code`, never on
  message text (#167).
- `download_upo()` fetches immediately. To poll until the UPO is ready, use
  `wait(timeout=..., poll_interval=...)` before `download_upo()` on a submission
  or a closed online or batch session (#169).
- `KSeFAuthError.exception_code` now reflects the KSeF code instead of always
  being `UNKNOWN_ERROR` (#167).
- The PyPI page now carries discoverability metadata: package keywords, a
  description naming KSeF 2.0, FA(3) and sync/async, `Natural Language`
  classifiers and project URLs (Homepage, Documentation, Repository, Issues,
  Changelog) pointing at `stackinghq.com`, `docs.stackinghq.com` and
  `github.com/stacking-hq/ksef2`. Both READMEs open with a plain-text
  "KSeF Python SDK" heading and a Polish sentence (#284, #285).
- `auth.tokens.list_page()` is supported, not deprecated: it stays the single
  request that takes KSeF's own continuation token, which resumable `page()`
  paging does not replace. `auth.tokens.list_all()` remains deprecated in favour
  of `auth.tokens.list()` (#265).
- `FormSchema` is written to JSON as its member name, such as `"FA3"`, in model
  dumps, saved state and pagination cursors, and reads back from that name or from
  the list form earlier versions wrote. A model holding a `FormSchema` now survives a
  JSON round trip, so an invoice search filtered by `invoice_schema` resumes from its
  cursor, and its JSON Schema is a string enum of the member names (#265).

### KSeF API

- Targets KSeF OpenAPI 2.9.0; API coverage is 100% of the 83 endpoints in the spec.
  The personal-permissions query response gains `ownerPermissions` and the
  `OwnerPermissionScope` enum in the raw models (#264).
- Policy: a breaking change forced by KSeF itself may ship in a minor release under
  a "KSeF API changes" heading. Breaking changes the SDK chooses to make need a
  new major version.

### Fixed

- Enum inputs now accept documented values case-insensitively across online session
  form codes, invoice export compression and sort order, FA(3) VAT markers, and PDF
  page sizes. Invalid enum inputs raise `KSeFArgumentError` with valid choices.
  Numeric VAT rates such as `23` and `Decimal("0.23")` are rejected; pass the FA(3)
  marker as a string, such as `"23"` or `"zw"` (#298).
- FA(3) tax exemptions write only the selected legal basis, and new-transport
  annotations can be attached without supplying other annotation fields (#179, #176).
- Give each invoice in the batch examples its own FA(3) number (#135).
- Compare `(method, path)` pairs in the API coverage check and enforce the result,
  so a missing or SDK-only endpoint fails the check (#129).
- Remove the invalid `[project] pythonpath` setting from `pyproject.toml` (#146).

### Build and CI

- Run the invoice workflows against KSeF TEST instead of skipping them (#138), on
  every push to `main`, pull request and dispatch through a new `integration.yml`,
  and in the release path with a check that rejects workflows that never ran (#139).
- Releases no longer dispatch a docs deployment. The ksef2-docs site picks up the
  new release on its daily run or a manual run (#154).
- Smoke-test the built wheel on Python 3.12, 3.13 and 3.14 before publishing, and
  add 3.14 to the CI matrix (#146).
- `scripts/validate_examples.py` rejects examples and documentation code blocks that
  import from a module path with an underscore-prefixed component;
  `scripts/validate_docs_paths.py` and the OpenAPI-version check cover the docs
  pages (#148, #153, #136).
- Public-module visibility checks cover the documented imports. The legacy
  compatibility gate checks the retained import paths and methods (#171).
- A docstring test and ruff pydocstyle keep every public API documented (#159).
- `scripts/validate_docs_markdown.py` checks the docs Markdown (#158).
- Remove the in-repo CLI script and its integration test; the CLI lives in the
  separate `ksef2-cli` package (#137).

### Docs

- Rewrite the examples and documentation snippets to import from public paths only;
  the one example that needs internals moved to `scripts/advanced_examples/` (#148).
- Document the public API contract, the "Deprecated APIs" table, the secrets and
  serialization rules and the KSeF-driven change policy, in English and Polish
  (#148, #150).
- Correct the 1.0.0 release notes (OpenAPI 2.8.1, collective-identifier surface),
  drop the stale pre-1.0 migration page and add drift gates (#136).
- Document every public API with Google-style docstrings (1428 of 1428 public
  units and 957 of 957 model fields). The docstrings are now the source of the
  generated API reference (#159).
- The SDK docs are plain Markdown instead of MDX (#158).

### Release history note

Two earlier versions never reached PyPI. v0.21.0 was bumped but never tagged; its
changes (OpenAPI 2.8.1) shipped in v0.22.0. The v0.22.1 tag points at a commit whose
project version was still 0.22.0, so the publish run failed its version check; its
fix (#118) shipped in v0.22.2. PyPI goes 0.20.0, 0.22.0, 0.22.2, 1.0.0.

### Breaking

- Wrap failed HTTP requests in `KSeFTransportError` (`code = "TRANSPORT_ERROR"`),
  so no public method lets an `httpx` exception escape and every SDK failure is a
  `KSeFException`. It covers every `httpx.RequestError`, plus `httpx.InvalidURL` and `httpx.StreamError`: connection and timeout
  failures, a response the HTTP client could not decode, and an abandoned redirect
  chain. The error carries the request `method`, the URL pathname as `path`
  (userinfo, host, query and fragment are dropped) and `outcome_ambiguous` for
  requests that may have reached KSeF; the original `httpx` exception stays
  available as `__cause__`. It does not subclass `httpx.HTTPError`, so handlers
  that caught `httpx.HTTPError` must name `KSeFTransportError` instead. Retries,
  retryable statuses and API error classification are unchanged, and
  `KSeFExternalTransferError`, `KSeFBatchUploadError` and
  `KSeFAuthTokenRedemptionError` now derive from `KSeFTransportError` while keeping
  their own codes, attributes and recovery behaviour (#268).

### Fixed

- Person permission queries no longer duplicate the entity name and no longer
  drop the entity address. `PersonPermissionDetail` maps the API's
  `subjectEntityDetails.fullName` to `entity_full_name` and exposes
  `subjectEntityDetails.address` as `entity_address`, replacing
  `entity_first_name` and `entity_last_name`, which held the same full name in
  both fields and discarded the address (#205).

## v0.22.2 (2026-09-25)

## v0.22.1 (2026-09-25)

### Fix

- Preserve invoice rejection details and extensions in `KSeFInvoiceRejectedError` for sync and async clients (#118).

## v0.22.0 (2026-09-25)

### Changed

- Derive `ksef2.__version__` from installed package metadata (#120).

## v0.21.0 (2026-09-24)

### Feat

- update OpenAPI spec to KSeF API 2.8.1 and regenerate models (#113)
- update OpenAPI spec to KSeF API 2.8.0 and regenerate models

## v0.20.0 (2026-09-15)

### Fix

- **limits**: support OpenAPI 2.8 rate limit groups

## v0.19.0 (2026-09-05)

### Feat

- establish documented `ksef2`, `ksef2.clients`, `ksef2.models`, `ksef2.fa3`,
  `ksef2.raw`, `ksef2.xades`, and `ksef2.profiles` compatibility surfaces
- add complete sync and async high-level workflows for authentication, sessions,
  invoices, tokens, permissions, certificates, limits, PEPPOL, and TEST data
- target KSeF OpenAPI 2.7.1 and expose collective-identifier workflows through
  matching sync and async public clients
- add the public FA(3) invoice builder, versioned draft state, and XSD conformance
- return one-time generated tokens before explicit activation polling
- version authentication and session resume-state documents
- store new SDK and CLI profiles under `~/.config/ksef`, while continuing to
  read existing `~/.config/ksef2-cli` profiles as a fallback

### Fix

- prevent automatic retries from consuming one-shot authentication redemption
- isolate presigned storage transfers from KSeF authentication and error middleware
- preserve protected batch recovery state when uploads fail
- redact bearer tokens, encryption material, and signed URLs from default output
- normalize invoice filter datetimes and reject ambiguous or reversed ranges
- reject invalid FA(3) invoice numbers before XML serialization

### Build

- verify release tags against source and wheel metadata before PyPI upload
- run live integration tests against the exact tagged release commit
- gate local FA(3), generated-artifact, coverage, and deprecation contracts

### Docs

- publish the 1.0 public API contract, migration guide, and bilingual workflow
  documentation

## v0.18.0 (2026-06-21)

### Feat

- **profiles**: add public profile store API
- **auth**: authenticate from ksef2-cli compatible profiles

### Docs

- expand English and Polish SDK profile documentation

## v0.17.1 (2026-06-16)

### Docs

- document public SDK exception contracts and API docstrings

## v0.17.0 (2026-06-04)

### Feat

- **fa3**: support gross unit price lines

## v0.16.0 (2026-05-21)

### Feat

- **api**: support OpenAPI 2.6 compression options

### Fix

- tolerate unknown auth method codes
- make pdf rendering dependencies optional

## v0.15.0 (2026-05-15)

### Feat

- **invoices**: merge metadata pagination helpers
- **invoices**: add metadata pagination helpers

## v0.14.1 (2026-05-13)

### Fix

- **invoices**: wait for invoice download availability

## v0.14.0 (2026-05-09)

### Feat

- **models**: change base model extra from forbid to ignore with warning logging

### Fix

- resolve pyright errors in alias-aware _warn_extra_fields
- **models**: make _warn_extra_fields alias-aware to avoid false warnings

## v0.13.3 (2026-05-08)

### Feat

- **api**: add support for new certificate fields introduced in the 2.5.0 API version update

## v0.13.2 (2026-05-04)

### Fix

- eliminate all beartype warnings
- **fa3**: require country codes for emitted addresses
- **fa3**: allow omitting system info and third-party country code

## v0.13.1 (2026-04-23)

### Fix

- adapt certificate SDK to updated spec

## v0.13.0 (2026-04-20)

### Feat

- **async**: restore _async core support

### Fix

- **async-invoices**: sanitize export part filename before writing

### Refactor

- **async**: consolidate async client implementation
- **builders**: simplify builders __init__ with lazy import via __getattr__
- **mappers**: rewrite permissions query_entity mapper to use spec enum matching
- **mappers**: split encryption response mapper into dedicated functions
- **async**: share client internals

## v0.12.0 (2026-04-17)

### Feat

- handle ProblemDetails (application/problem+json) error responses

### Fix

- preserve ProblemDetails error semantics
- **type**: add type arguments for generic dict container
- correct AllowedIps list constraints from ge/le to max_length

## v0.11.2 (2026-04-09)

### Fix

- **fa3**: avoid beartype JsonDict forward refs

## v0.11.1 (2026-04-09)

### Feat

- **fa3**: annotate builder parameter metadata

## v0.11.0 (2026-04-08)

### Feat

- add public FA3 builder drafts
- rework FA3 builders and invoice mapping
- **new-fa3**: add builder and sample test
- **fa3**: finish correction and advance fields
- **fa3**: model invoice body contexts
- **fa3**: add correction party models
- **fa3**: add transaction conditions mapper
- **fa3**: add payment mappers and brochure tests
- **fa3**: add attachment spec mappers and tests
- refine attachment models and add validation logic
- introduce invoice footer models
- refine header model fields and docstring
- **fa3**: add invoice builder and fa3 body validation
- **fa3**: introduce invoice body model
- **examples**: add fa3 invoice export example
- **fa3**: add invoice models and mappers

### Fix

- clean up basedpyright typing
- stabilize FA3 mapper roundtrips
- restore fa3 builder entrypoint
- **fa3**: correct buyer identifier mapping

### Refactor

- **fa3**: align builder context names
- **fa3**: regenerate schema models as dataclasses

## v0.10.0 (2026-03-19)

### Feat

- **invoices**: add metadata-only exports and invoice schema filtering
- **sessions**: add FA_RR form schema support for session requests

## v0.9.2 (2026-03-14)

### Fix

- **auth**: add support for ksef certificate authentication

## v0.9.1 (2026-03-13)

### Fix

- **auth**: accept ec private keys in with_xades
- update OpenAPI spec refresh workflow

## v0.9.0 (2026-03-07)

### Feat

- **logging**: add package structlog helpers
- add batch upload workflow
- add client lifecycle and transport config
- expand client layer with dedicated modules for all API domains
- reorganize infra mappers into domain-specific modules
- refactor domain models, remove deprecated module
- refactor core infrastructure with middleware support
- refactored certifacets client, mappers and models layers
- refactor the endpoints layer along with comprehensive unit tests, 100% coverage
- move Peppol from services to clients, improve API, add method with internal pagination

### Fix

- **mappers**: handle unsupported authentication method codes
- **permissions**: add entity grants query endpoint
- **logging**: remove duplicate logger imports
- **examples**: remove invalid demo testdata grants
- **auth**: register auth response mapper

### Refactor

- **scripts**: remove obsolete api playground script
- **types**: tighten public literal type surface
- **sdk**: split session clients and refresh release docs
- **cleanup**: remove obsolete docs and legacy request mappers
- reorganize examples and harden xml and session handling
- **examples**: standardize example script execution and layout
- narrow public enum surface
- refresh generated spec and tooling
- consolidate services layer, add InvoicesService
- update scripts and examples for new API
- improve testdata service API and cleanup tracking
- restructure API facade and client layer

## v0.8.0 (2026-02-20)

### Feat

- add pyrightconfig.json file for basedpyright static analysis
- add CLI tool for downloading invoices and exporting to PDF
- add invoice PDF export with XSLT rendering support
- introduce new exception type for timeout errors
- add FA(3) models generated from schemat.xml document
- add invoice renderers for CSV and HTML output
- add FA3 domain models and invoice mappers
- add FA3 schema models and code generation

## v0.7.1 (2026-02-18)

### Feat

- add example for bulk purchase invoice download across multiple entities
- add certificate loading helpers and DEMO/PROD XAdES docs

### Fix

- resolve bugs discovered by e2e example tests
- limit export date range to 90 days (KSeF max 3 months per request)

## v0.7.0 (2026-02-17)

### BREAKING CHANGE

- Services now receive access_token in constructor
- PermissionsService, CertificateService, TokenService, LimitsService refactored
- Remove permissions from OnlineSessionClient (now on AuthenticatedClient)
- Consistent API pattern: client.auth.* for authenticated operations

### Feat

- add AuthenticatedClient with consolidated authenticated operations
- complete 100% API coverage with Peppol, batch sessions, and session UPO endpoints
- add certificates endpoints (7 endpoints)
- add list tokens endpoint (GET /tokens)

### Refactor

- services store access_token internally, remove per-method token params

## v0.6.3 (2026-02-17)

### Feat

- add testdata endpoints (block/unblock context, revoke attachments, production rate limits)

## v0.6.2 (2026-02-16)

## v0.6.1 (2026-02-16)

### Fix

- resolve type issues in permissions spec imports and bump version to 0.6.1

## v0.6.0 (2026-02-16)

### Feat

- add permissions endpoints, docs, and bump version to 0.6.0

## v0.5.0 (2026-02-16)

### Feat

- add invoice query, export, and download endpoints

## v0.4.0 (2026-02-16)

### Feat

- update example scripts and add session workflow
- add invoice status, UPO endpoints, and session query support
- add UPO_NOT_FOUND and NOT_PROCESSED_YET exception codes

### Fix

- replace session token header with bearer authentication
- prevent double base64 encoding of encrypted token in auth

## v0.1.2 (2026-02-15)

### Feat

- add OpenAPI version tracking and supplemental schemas
- add example scripts and utilities
- add exception codes and improve error handling

## v0.2.0 (2026-02-14)

### Fix

- correct API URL paths and token authentication

## v0.1.1 (2026-02-14)

### Fix

- **types**: resolve all 22 basedpyright errors
- **types**: use Middleware protocol instead of concrete KSeFProtocol

### Refactor

- **models**: remove unused deprecated model re-exports and clean up imports

## v0.1.0 (2026-02-14)

### Feat

- update services / add context managed cleanup for test data service
- update mappers
- inject middleware that maps error responses into SDK exceptions
- add endpoints registry and fix some typos in urls and used http methods
- calculate coverage info based on openapi.json spec and implemented endpoints
- add API coverage badge
- add remaining SDK modules, config, codecs, and lock file
- add auth service with token and XAdES authentication
- add XAdES authentication, token management, and testdata client
- implement KSeF SDK with auth, sessions, and invoice sending

### Fix

- **ci**: ignore non-zero exit from coverage script
- add build-system to pyproject.toml so package is installable
- **ci**: add missing Python install step in coverage workflow
- align unit tests with updated API schema and architecture
- register testdata endpoints and fix endpoint URL
- use hex color values for coverage badge compatibility
- use master branch in coverage badge URL
- update API coverage badge URL to match current repo
- add overloads to http post/request for correct return types

### Refactor

- simplify limits API with fetch-modify-post workflow
- replace url properties with class fields in all endpoints
- rename package
- move legacy clients, models, and mappers to _deprecated
- remove obsolete modules superseded by new architecture
