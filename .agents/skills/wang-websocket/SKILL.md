---
name: wang-websocket
description: "Use strict RFC6455 codecs and optional verified bounded trusted-loopback socket lifecycle."
---

<!-- wang-library-agent-skill:v1 -->
# wang-websocket

Use the exact package API, not a guessed standard-library equivalent.

- Package: `wang-websocket`, manifest version `0.1.0`, entry `src/lib.wang`.
- Source revision: `b4a5c41c2f68817f6fd55813736dbf84a91a4f50` (reviewed source, not a release tag).
- Catalog source evidence: `550b7aae34020337fbaa6eacbc49d0074ac0ca54` (historical proof may differ from the source revision).
- Declared dependency aliases: none. Preserve a checked lock and the configured shared cache.
- Read `wang.toml`, `src/lib.wang`, and `README.md` before implementing a consumer; exact signatures and limitations live there. Relative imports are case-sensitive.
- For a new consumer, the named-ref descriptor is `websocket = { git = "https://github.com/neko233-com/wang-websocket", branch = "main" }` under `[dependencies]`. Verify the resolved commit against the source you reviewed and retain its exact lock. Import with `import websocket;`. Do not silently update an existing lock.

## Choose the API

`ValidateUpgradeRequest`, `ValidateUpgradeResponse`, `DecodeFrameForPeer`, `NewMessageDecoder`, `DecodeMessagePart`, `ConnectLocalClient`, `AcceptLocalServer`, `SendMessage`, `SendControl`, `Receive`, `ReceiveWithCancellation`, `Close`

- Validate exact expected host/origin/subprotocol; feed complete frames to single-owner decoder with direction and message-size caps.
- Optional trusted loopback client/server: explicit 127.0.0.1 endpoint/socket; expected target/host/origin/protocol and optional canonical 32-byte bearer SHA256 digest after admitted policy. Caller supplies CSPRNG nonce/bearer and fresh mask for every client send. Never log credentials.
- Single-owner bounded raw message/control receive; inspect Code and Complete, reply ping/pong/close explicitly, immutable fragment deadline and cancellation/partial failure closes. SendMessage complete data only, SendControl explicit, unknown send closes/no replay. Use independent Python fixture only disposable loopback.

## Boundaries

- Pure codec remains independent; socket lane trusted loopback only, no TLS/remote auth, secure randomness generation, constant-time auth claim, implicit extension/redirect, auto replay/control replies, concurrent owner I/O or fragmented outbound socket API.

## Local validation

- Start with `wang check .`; run only the affected existing test group(s): `tests/Upgrade.test.wang`, `tests/Websocket.test.wang`, `tests/SocketPolicy.test.wang`.
- Example from repo root: `wang test tests/Upgrade.test.wang --strict -j 1` and `wang test tests/Upgrade.test.wang --strict --native -j 1`. These are commands, not new verification receipts. For socket changes run `WANG_GATE_COMPILER=<frozen wang> python3 -B integration/RunSocketLoopback.py` (independent local peer, actual 11 VM/native scenarios). Use only the changed test group during development; use explicit synthetic/local service fixtures and remove only owned scratch processes/files.
- If the checked compiler or dependency rejects older syntax, migrate intentionally with tests; never disable ownership to hide a diagnostic. Do not claim TLS, live service, platform or production acceptance beyond actual evidence.
