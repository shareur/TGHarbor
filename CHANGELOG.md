# Changelog

This project follows a Keep a Changelog style while it remains pre-1.0.

## Unreleased

## 0.2.4 - 2026-12-18

This corrective patch release on the schema-4 public release line accepts Telegram's
bare `?single` share flag on supported message links and includes the Docker image
verifier corrections needed for read-only verification of an existing immutable image.
It does not move the published `0.2.3` tag or its recorded image digest.

### Added

- Read-only `Docker image verification` workflow (`.github/workflows/docker-verify.yml`)
  and a `verify-existing` release-contract mode for an already published immutable
  image. The workflow is manually dispatchable for a stable tag, has read-only
  repository permissions, no Docker Hub secrets or environment, checks out the
  verifier from the exact protected default-branch commit, discovers the immutable
  index digest anonymously, requires the four expected tags to converge, and runs only
  existing-image verification. It never logs in, builds, pushes, retags, deletes, or
  mutates a registry or GitHub ref.

### Fixed

- Telegram message links now accept the exact bare lowercase `?single` share flag for
  the already-supported public and private message-link forms, without changing peer
  or message-ID interpretation. The flag is discarded before normalization, so query-free
  links remain unchanged and no query text enters stored identifiers, filenames, logs,
  SQL, or provider calls. Other query parameters, values, duplicates, case variants,
  fragments, credentials, alternate hosts, extra path segments, and malformed IDs remain
  rejected.
- The read-only `Docker image verification` workflow now authenticates its GitHub
  metadata reads with the ephemeral `github.token`, scoped to the two resolver and
  verification metadata steps. Tag and default-branch resolution therefore works for a
  private repository without anonymous GitHub REST 403 failures. The token is restricted
  to canonical GitHub API endpoints and is never used for Docker Hub or registry
  authentication, Git remotes, command arguments, summaries, or the image runtime.
- The Docker release verifier now separates history scanning from layer scanning by
  authority. History scanning rejects secrets, credential-bearing URLs, sensitive
  `ENV`/`ARG` names and assignments, unsafe runtime defaults, and payload paths only
  where instruction semantics carry reliable intent: precisely parsed `COPY`/`ADD`
  source and destination operands and `ENV`/`ARG` values. The runtime default
  `TGHARBOR_CONFIG=/config/config.yaml` is therefore accepted, while a copied `.env`,
  configuration file, test, Git, session, database, or log artifact still fails, and a
  secret embedded in a `RUN` command, `ENV`/`ARG`, URL, author, or comment fails even
  when no file remains. Opaque shell text in Docker-generated base-image history is no
  longer treated as payload evidence, so ordinary arguments such as `test`, `tests`, or
  `config.yaml` and shell, linker, or printf escape syntax such as
  `-Wl,-rpath='\$\$ORIGIN/../lib'` or `printf "*%s\n"` are accepted; malformed
  structured instructions and non-string history fields fail closed. The per-layer
  archive scan is unchanged and remains the authoritative forbidden-payload control: it
  inspects every layer independently, so a forbidden file deleted by a later layer,
  whitelisted, or replaced, including an `.env` removed by `RUN rm`, still fails.
- Layer scanning accepts only the canonical tar root directory marker `.` with
  directory metadata and rejects non-directory or duplicate root markers, unsafe link
  or device metadata, and dot components that would bypass normalization, forbidden
  name, traversal, absolute path, backslash, or link-target checks. Absolute symlink
  and hardlink targets are now validated as container-root-relative paths instead of
  being rejected as host-absolute: the leading root is stripped and every component is
  checked under the same image-root forbidden-path policy, so the legitimate Debian
  `etc/alternatives/awk -> /usr/bin/mawk` link is accepted while ambiguous roots,
  traversal, backslashes, Windows drive forms, and targets resolving to forbidden
  directories, basenames, or suffixes still fail. Relative symbolic-link targets keep
  resolving against the member parent, hardlink names stay archive-root-relative, and
  links are never extracted or followed. Layer policy now separates globally sensitive
  paths from project- and runtime-owned payload layout: repository metadata, local
  documentation, secrets, configuration, sessions, databases, and unrecognized log
  paths remain globally forbidden, while dependency-owned test fixtures inside a
  non-project Python `site-packages` or `dist-packages` package and the legitimate
  Debian package-manager logs `var/log/alternatives.log`, `var/log/apt/history.log`,
  `var/log/apt/term.log`, and `var/log/dpkg.log` are accepted. Project test directories
  in `/app`, `/src`, the installed TGHarbor package, runtime mount roots, and alternate
  locations remain rejected.
- Provenance verification supports the BuildKit SLSA v1 shape observed from the
  published image, binding
  `predicate.buildDefinition.externalParameters.configSource` and
  `predicate.buildDefinition.resolvedDependencies` to one canonical source URI and
  revision, binding the resolved Git dependency primarily through `digest.gitCommit`
  with `digest.sha1` accepted only as a compatible alias, while rejecting conflicting,
  multiple, malformed, build-argument-only, or mixed legacy source shapes.

### Notes

- These corrections enable verification-only recovery for an image whose immutable
  tag and digest already exist. They do not move the published `v0.2.3` tag or its
  recorded image digest. `0.2.4` aligns the package, runtime, Docker build default,
  Compose example, and release procedure; the database schema remains 4 and no
  migration is required. No new image publication or deployment is claimed by this
  release preparation. Verification of the existing `v0.2.3` image remains a separate
  read-only operation, and no existing-image verification run has been executed yet,
  so no recovery or release success is claimed.

## 0.2.3 - 2026-11-24

This release changes the public release line substantially relative to the published
`0.2.2` source snapshot. The Telegram interaction workflow, durable interaction
storage, and album batch notifications described below shipped in the `0.2.1`
container image line but were absent from the `0.2.2` source snapshot. `0.2.3`
restores that production-compatible behavior to the public release line, so the
previous snapshot's queue, prompt, result, and notification behavior is replaced
rather than preserved.

### Added

- Integrated one-card, edit-first Telegram interaction workflow for keep, rename,
  archive, rename + archive, directory choice, new-directory prompts, confirmation,
  visible working state, and results. These actions edit the originating message and
  fall back to exactly one replacement only when the original is invalid, missing,
  not authored by the Bot, or no longer editable.
- Durable prompt delivery: a text reply edits its stored prompt message, prompt
  anchors are rebound with an expected-value compare-and-swap, invalid or
  slash-prefixed folder input stays on the prompt, and one active text workflow per
  actor is enforced.
- Durable result and retry delivery: a committed single-file or terminal batch
  organization keeps a `result-pending` row, and a partial batch keeps a
  `retry-pending` row, until the final card or Retry card is known delivered. A send
  return without a positive message identity is ambiguous and keeps the row pending;
  startup restores the card from current catalog state without rerunning the
  organization.
- One at-least-once album batch notification per requester, including startup redrive
  of unsent notices and a persistent `Retry move` action after a partial batch move.
- Startup recovery that marks eligible interrupted jobs paused, then sends each
  authorized user one best-effort message with the version, a server-local timestamp
  with timezone, and their own paused count. View is requester-scoped, Continue
  resumes only that requester's paused jobs and wakes workers, and repeating Continue
  reports zero without error.
- Transactional schema v2-to-v4 upgrade chain (v2 → v3 → v4) applied automatically at
  first start, adding the interaction prompt-message anchor plus in-place pagination
  and durable result-delivery state. Each step runs in one explicit SQLite
  transaction, and a failed step rolls itself back and stops initialization.
- Startup commands, callback routing, authorization, and expiry for the restored
  interactions, including per-session failure isolation that cannot abort startup or
  change job state.

### Changed

- Limit Telethon's logger namespace to `ERROR` or stricter so `logging.level` no
  longer enables high-volume Telethon `INFO` traffic. TGHarbor's own loggers keep
  following the configured level, and propagation is unchanged.
- Report SQLite and storage-adapter failures with sanitized persistence diagnostics:
  a fixed category, exception class name, and numeric SQLite primary code or `errno`,
  without raw exception text, SQL, parameters, paths, or a chained cause. Transient
  categories (`busy`, `io`, `disk-full`, `permission`, `read-only`, `open`) keep the
  existing retry/backoff behavior, while permanent categories (`corrupt`, `schema`,
  `integrity`, `adapter`, and the `database` fallback) fail the job instead of
  repeating an unrecoverable operation. A worker-pool persistence failure no longer
  stops that worker, repeated identical permanent failures are logged once per
  fingerprint, and repeated transient failures are aggregated instead of flooding the
  log.
- Persist provider failure details only when they exactly match the fixed messages
  used by the built-in Telegram provider; any other provider message is reduced to
  the exception class name before it is logged or stored.
- Raise the SQLite busy timeout to 15 seconds for every connection, including
  initialization, to tolerate short writer contention in the default rollback-journal
  mode.
- Docker release validation now rejects an existing exact version or `sha-<commit>`
  tag before registry login, requires the candidate to be newer than the highest
  published stable version even when mutable aliases are absent, and allows the
  derived minor and `latest` aliases only when they point forward from the highest
  published stable release for their scope. Each present alias is resolved anonymously
  and must bind its OCI index, both platform manifests and configs, canonical source
  label, stable version label, and full revision prefix to a `sha-*` tag sharing the
  digest; naming alone is insufficient. Registry metadata errors, platform divergence,
  malformed labels or media types, digest mismatches, rollback targets, and inconsistent
  pagination fail closed.
- The release workflow now builds from the validated full commit SHA instead of the
  mutable tag ref, pins the credential-scoped workflow-source checkout to the exact
  default-branch SHA resolved by the validation job, and verifies provenance source and
  revision through the typed BuildKit source fields rather than arbitrary nested
  strings. Malformed GitHub run number or attempt fields produce a controlled failure.

### Fixed

- Downloads without a Telegram filename now derive a safe extension from the media
  extension or MIME type instead of always writing `.bin`.
- Detailed completion and failure summaries include the short job ID as `Job`
  immediately after the title, and Keep preserves the completion summary while
  stating that the file remains in Inbox.
- Directory, confirmation, cancellation, partial-failure, and stale/expired feedback
  edit the originating card instead of creating a chain of new messages.
- A failed, cancelled, or interrupted final edit or send no longer loses the only
  recoverable result, and the library mutation and pending transition are one
  cancellation-safe critical section.

### Notes

- An installation upgrading from the published `0.2.2` release (schema 2) upgrades to
  schema 4 automatically on first start: back up the database, sessions,
  configuration, and complete download root first, and follow
  [303 — v0.2 upgrade and rollback](docs/3-operations/303-v0-2-upgrade.md). An
  existing schema-4 installation starts in place with no migration step, no
  configuration change, and no new configuration key. A database whose schema version
  is newer than 4 is refused.
- The tests were extended for the migration chain, interaction state transitions,
  batch notifications, pause/continue recovery, persistence diagnostics and log
  hygiene, and the publication, distribution, and release metadata gates.
- Container images: the `0.2.3` release publishes `0.2.3`, `0.2`, `latest`, and
  `sha-<commit>` tags for `linux/amd64` and `linux/arm64` from the validated release
  commit. The exact version and `sha-*` tags are immutable, while the minor and
  `latest` tags are forward-only aliases whose prior image identity is verified from
  OCI labels before login. The published image digest remains the immutable identity,
  and the recorded `0.2.1` image digest remains an immutable historical record.

## 0.2.2 - 2026-11-13

### Changed

- Formatting-only source maintenance release that restores the repository formatting
  gate on the initial public source snapshot. It changes no runtime behavior, adds no
  container image, and does not contain the Telegram interaction workflow described
  under `0.2.1`. No tag was moved and no image was republished.

## 0.2.1 - 2026-11-07

### Added

- Persistent Telegram interaction state so keep, rename, archive, directory,
  confirmation, and pagination actions survive process restarts.
- Startup recovery controls that show or continue only the requester's interrupted
  paused jobs.
- Detailed completion notices with the final catalog name, logical folder, stored
  size, server-local timing, speed, requester, and source.
- Album `Move all to new folder` action that rejects stale selections and keeps a
  persistent retry action after partial results.
- Durable at-least-once delivery of one per-requester album batch notice, including
  startup redrive of unsent notices.
- Integrated one-card Telegram UX: completion-card actions edit the originating
  message through directory choice, new-directory prompt, confirmation, visible working
  state, and result; Back and Cancel controls; and a single replacement send when an edit
  is unavailable.
- Directory chooser context, recent-use ordering, explicit empty state, and
  relative-path validation that keeps invalid or slash-prefixed input in the waiting
  step without creating a job.
- One active text workflow per actor, with deterministic routing before link
  submission and `/cancel` support for the active prompt.
- Best-effort Bot command-menu registration for default and all-private-chat scopes
  with per-scope failure isolation.
- Transparent intake messages with source, pending status, and next `/status`
  guidance, plus album count and Move all timing.
- Transactional schema v1/v2/v3-to-v4 migration, including the interaction prompt-
  message anchor for edit-first prompts and in-place pagination.

### Fixed

- Downloads without a Telegram filename now derive a safe extension from the media
  extension or MIME type instead of always writing `.bin`.
- Detailed completion and failure summaries now include the short job ID as `Job`
  immediately after the title, and Keep preserves the completion summary while stating
  that the file remains in Inbox.
- Directory, confirmation, cancellation, partial-failure, and stale/expired feedback no
  longer creates a chain of new messages when the originating card can be edited.
- A committed single-file or batch organization keeps a durable `result-pending` or
  `retry-pending` interaction row until the final result card is known delivered, so a
  failed, cancelled, or interrupted final edit or send no longer loses the only
  recoverable result. The library mutation and pending transition are one
  cancellation-safe critical section, including new-directory creation and batch
  organization; an outer cancellation settles them before propagating. A send return
  without a positive message identity is treated as ambiguous and keeps the row
  pending. Restart reconstructs the card from current catalog state without rerunning
  organization, renews recovered working and retry expiries, lists all pending rows
  without a fixed backlog cap, retries move only remaining Inbox members, and repeated
  identical moves or directory creations do not duplicate audit rows. The schema
  remains v4 with no migration required.

## 0.2.0 - 2026-11-07

### Added

- Shared Inbox/Archive file catalog and authorized-user organization commands.
- Readable bounded Telegram metadata and human-readable size rendering.
- Persistent inline keep, rename, archive, directory, confirmation, cancellation, and
  pagination interactions.
- Transactional schema v1-to-v2 migration, legacy storage reconciliation, and
  organization crash recovery.
- Release security workflow, dependency auditing, and open-source community files.

### Changed

- `/status` now lists only requester-owned pending/running jobs; terminal results use
  `/history`.
- Completed files now enter a shared flat Inbox instead of per-job UUID directories.

## 0.1.0

- Initial dual-session Telegram downloader, persistent queue, Worker pool, safe local
  storage, Bot status/cancel commands, and Docker deployment configuration.
