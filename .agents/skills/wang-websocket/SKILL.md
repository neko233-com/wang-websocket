---
name: wang-websocket
description: "Validate strict RFC6455 upgrade and decode bounded role-aware frames/reassembled messages."
---

<!-- wang-library-agent-skill:v1 -->
# wang-websocket

Use the exact package API, not a guessed standard-library equivalent.

- Package: `wang-websocket`, manifest version `0.1.0`, entry `src/lib.wang`.
- Source revision: `550b7aae34020337fbaa6eacbc49d0074ac0ca54` (reviewed source, not a release tag).
- Catalog source evidence: `550b7aae34020337fbaa6eacbc49d0074ac0ca54` (historical proof may differ from the source revision).
- Declared dependency aliases: none. Preserve a checked lock and the configured shared cache.
- Read `wang.toml`, `src/lib.wang`, and `README.md` before implementing a consumer; exact signatures and limitations live there. Relative imports are case-sensitive.
- For a new consumer, the named-ref descriptor is `websocket = { git = "https://github.com/neko233-com/wang-websocket", branch = "main" }` under `[dependencies]`. Verify the resolved commit against the source you reviewed and retain its exact lock. Import with `import websocket;`. Do not silently update an existing lock.

## Choose the API

`ValidateUpgradeRequest`, `ValidateUpgradeResponse`, `DecodeFrameForPeer`, `NewMessageDecoder`, `DecodeMessagePart`

- Validate exact expected host/origin/subprotocol; feed complete frames to single-owner decoder with direction and message-size caps.

## Boundaries

- No integrated socket/TLS, implicit extension negotiation or origin trust; protocol failure poisons decoder.

## Local validation

- Start with `wang check .`; run only the affected existing test group(s): `tests/Upgrade.test.wang`, `tests/Websocket.test.wang`.
- Example from repo root: `wang test tests/Upgrade.test.wang --strict -j 1` and `wang test tests/Upgrade.test.wang --strict --native -j 1`. These are commands, not new verification receipts. Use only the changed test group during development; use explicit synthetic/local service fixtures and remove only owned scratch processes/files.
- If the checked compiler or dependency rejects older syntax, migrate intentionally with tests; never disable ownership to hide a diagnostic. Do not claim TLS, live service, platform or production acceptance beyond actual evidence.
