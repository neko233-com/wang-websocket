---
name: wang-websocket
description: "Use strict RFC6455 codecs and optional verified bounded trusted-loopback socket lifecycle."
---

<!-- wang-library-agent-skill:v1 -->
# wang-websocket

Use the exact package API, not a guessed standard-library equivalent.

- Package: `wang-websocket`, manifest version `0.1.0`, entry `src/Lib.wang`.
- Source revision: `e1a4d3bc3921b39322c3f097d0abc4a800a8e02a` (reviewed source, not a release tag).
- Catalog source evidence: `b4a5c41c2f68817f6fd55813736dbf84a91a4f50` (historical proof may differ from the source revision).
- Declared dependency aliases: none. Preserve a checked lock and the configured shared cache.
- Read `wang.toml`, `src/Lib.wang`, and `README.md` before implementing a consumer; exact signatures and limitations live there. Relative imports are case-sensitive.
- For a new consumer, the named-ref descriptor is `Ws = { git = "https://github.com/neko233-com/wang-websocket", branch = "main" }` under `[dependencies]`. Verify the resolved commit against the source you reviewed and retain its exact lock. Import with `import Ws;`. Do not silently update an existing lock.

## Choose the API

`ValidateUpgradeRequest`, `ValidateUpgradeResponse`, `DecodeFrameForPeer`, `NewMessageDecoder`, `DecodeMessagePart`, `ConnectLocalClient`, `AcceptLocalServer`, `SendMessage`, `SendControl`, `Receive`, `ReceiveWithCancellation`, `Close`

- Validate exact expected host/origin/subprotocol; feed complete frames to single-owner decoder with direction and message-size caps.
- Optional trusted loopback client/server: explicit 127.0.0.1 endpoint/socket; expected target/host/origin/protocol and optional canonical 32-byte bearer SHA256 digest after admitted policy. Caller supplies CSPRNG nonce/bearer and fresh mask for every client send. Never log credentials.
- Single-owner bounded raw message/control receive; inspect Code and Complete, reply ping/pong/close explicitly, immutable first-fragment deadline; partial/invalid/cancel failure closes without replay. Use WANG_GATE_COMPILER=wang python3 -B integration/RunSocketLoopback.py for independent local peer modes.
- On verified desktop Wang core777b493d generate fresh 16-byte client key Result then BaseEnc.base64(true).encode(raw bytes), no UTF8 coercion. Each frame fresh4B Result→Crypto.HexEncode mask; optional bearer independent32B/64 hex. Stop on entropy failure, no hidden retry or logging.

## Boundaries

- No TLS, implicit extension negotiation, external auth guarantee, arbitrary public sockets or automatic replay/reconnect; protocol failure poisons decoder or closes transport. Outbound SendMessage is complete only, not outbound fragmentation.

## Local validation

- Start with `wang check .`; run only the affected existing test group(s): `tests/SocketPolicy.test.wang`, `tests/Upgrade.test.wang`, `tests/Websocket.test.wang`.
- Example from repo root: `wang test tests/SocketPolicy.test.wang --strict -j 1` and `wang test tests/SocketPolicy.test.wang --strict --native -j 1`. These are commands, not new verification receipts. Use only the changed test group during development; use explicit synthetic/local service fixtures and remove only owned scratch processes/files.
- If the checked compiler or dependency rejects older syntax, migrate intentionally with tests; never disable ownership to hide a diagnostic. Do not claim TLS, live service, platform or production acceptance beyond actual evidence.

- Exact current strict retirement compiler19f2689, CWANG=0 ownership clean and VM 12/12 local synthetic actual; historical native/live receipts remain separately scoped.

- Message decoder terminal storage (source commit `010a03f016ed72e600c30ff8eaf3965d4fc39bd2`): the first protocol error or delivered Close drops the receiver-owned reassembly buffer reference; repeated terminal calls still report `decoder_failed`, and ordinary completed messages retain reusable capacity. This is not an immediate allocator/RSS reclamation guarantee. Exact Wang 1.1.0 stock `CWANG=0` Linux x64, complete Lib and new test strict ownership checks passed; both selected `tests/MessageDecoderRetirement.test.wang` cases passed Source and Native (2/2 each). No actual sockets, old suite, WBC, TLS, external services or additional platforms were run for this stage.
