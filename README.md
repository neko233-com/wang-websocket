# wang-websocket

English | [简体中文](README-CN.md)

Bounded RFC 6455 handshake-key and frame/message codec written in Wang, for use
with a caller-owned transport, plus an optional bounded trusted-loopback socket client/accepted-server lane. The pure codec remains independently usable.

## API

- `AcceptKey` validates a 16-byte Base64 client key and computes SHA-1/Base64
  accept token (RFC vector). Returns empty on an invalid key.
- `EncodeFrame` and `EncodeFragment` emit canonical size fields (including
  64-bit extended lengths), mask XOR and control frame validation. Empty
  return is invalid input.
- `DecodeFrame` is a bounded standalone codec, accepts either mask direction.
  `DecodeFrameForPeer(hex, expectMasked, limit)` also enforces direction:
  receiving servers require client masks; receiving clients require no mask.
- `Frame.Consumed` counts **hex characters**, allowing concatenated frames
  within the global max input budget. Decode validates hex, reserved bits,
  opcode, canonical length, high bit, control fragmentation and payload,
  close codes/reason UTF-8 and complete text UTF-8.
- `NewMessageDecoder(expectMasked, limit)` and `DecodeMessagePart` accept one
  complete frame at a time, track fragmented message ordering and total bytes,
  validate assembled text UTF-8 and allow interleaved controls. Protocol errors
  poison the state; a close frame ends the message decoder. Control payload cap
  is independent of user message cap.

Max payload/message size 16 MiB configurable down. Frame decoding bounds the
whole supplied hex input to at most one 16 MiB frame plus header; the
message decoder allocates the configured capacity. Use smaller limits on
memory-constrained targets; callers must collect complete frames before using
the message decoder.

## Security and scope

The client mask is caller-supplied **fresh unpredictable four-byte mask per
frame**. This module does not generate mask or handshake nonce randomness,
in the pure codec perform socket-level upgrades/connection lifecycle, negotiate extensions, handle TLS or automatically reply to control frames. The optional loopback lane below integrates verified HTTP upgrade and socket lifecycle. Ping/Pong/Close convenience encoders produce unmasked frames
appropriate for server messages. Clients must use masked encoders.
Only base protocol opcodes are accepted; close-code policy accepts
1000-1014 except 1004-1006, and 3000-4999. No extension-registered codes.

## Local verification (2026-12-28)

Wang 1.0.9 release compiler, Apple Silicon: `wang test tests --strict -j 1`
and `wang test tests --strict --native -j 1` each 7/7 passed, zero unsupported.
Golden RFC6455 accept-key and masked Hello, 125/126 and 65536 byte lengths,
invalid hex, mask role, RSV, reserved opcode, malformed/oversized length,
control frames, close reason, split UTF-8 and fragmented sequence validation.
No live WebSocket endpoint, TLS, WBC or cross-platform claims.

Reference: [RFC 6455](https://www.rfc-editor.org/rfc/rfc6455).


2026-12-29: canonical Wang `const` declaration migration. Current Mac arm64
compiler passed strict VM/native targeted suites 7/7 each. This receipt
does not add production transport, TLS or cross-platform guarantees.

## Strict HTTP upgrade header codec (2026-12-29)

`ValidateUpgradeRequest(raw, expectedTarget, expectedHost, expectedOrigin,
selectedProtocol)` validates one complete ASCII HTTP/1.1 header block (max
16 KiB, 64 fields) ending at CRLFCRLF; no trailing frame bytes are accepted.
Expected target/host/origin are independently trusted configuration. An empty
expectedOrigin requires the Origin header to be absent (for explicitly
non-browser use); browser origins must exactly match the configured valid
HTTP(S) origin. This is not authentication or arbitrary origin approval.

The strict subset requires GET, version 13, a canonical 16-byte Base64 key,
Connection: Upgrade token and Upgrade: websocket. Header names and Upgrade/
Connection tokens are case-insensitive; subprotocol tokens are case-sensitive.
Names must be HTTP tokens, duplicates/folding/invalid lines are rejected;
body framing, Expect and any extension header are refused. The selected
subprotocol (if nonempty) must have been explicitly offered. Success returns
a complete 101 response; no socket side effect.

`ValidateUpgradeResponse(raw, clientKey, expectedProtocol)` checks final HTTP/1.1
101 status, framing, canonical accept key and exact expected subprotocol;
an unexpected selected protocol or extension is refused. Caller must generate
a fresh unpredictable client key and masking bytes, parse headers at their
exact transport boundary, preserve trailing frame bytes separately, authorize
the session and manage deadlines/TLS. No implicit extension negotiation,
redirect or transport lifecycle is provided.

Current Mac arm64 compiler: existing frame suite 7/7 VM/native, focused new
upgrade suite 4/4 each (11 per lane in separate invocations). RFC 6455 golden
response, duplicate/folded/malformed/body-framing, origin/host/target, protocol
and accept mismatches, and caller-owned actual local TCP upgrade followed by
a masked Hello frame all passed. This is a codec + small loopback fixture,
not a production WebSocket client/server, TLS or other platform validation.

[Generated bilingual API HTML](docs/API.html) became 12 exported codec functions at that stage. Regenerate from source: `wang run tools/GenerateApi.wang`.

Strict ownership follow-up: fragmented frame and poison-state mutation reside inside the single-owner MessageDecoder. Public wrapper unchanged. Strict package and frame consumer checks pass; 7 affected frame/reassembly VM/native tests each. Prior separate 4 handshake tests not rerun in this owner-only stage.

## Optional verified trusted-loopback socket lifecycle

`ConnectLocalClient(address,target,host,origin,protocol,clientKey,bearerToken,limit,timeoutMs)` opens only canonical `127.0.0.1:port`, validates exact HTTP upgrade response/accept/protocol, no redirect. `AcceptLocalServer(socket,target,host,origin,protocol,expectedBearerDigest,limit,timeoutMs)` takes ownership of a valid accepted socket on loopback at both ends, validates exact trusted target/Host/Origin/subprotocol before sending 101, and optionally requires exact `Authorization: Bearer <64-lower-hex>` matching configured SHA256 of decoded 32-byte token. Empty expected digest requires Authorization absent. Client key and bearer must be caller-generated from an appropriate CSPRNG; fresh 4-byte mask per client frame supplied explicitly. This module does not generate secure randomness, promise constant-time authorization comparison, implement external identity/cookie policy or TLS; never expose credentials outside trusted loopback, never log raw tokens. Failed admission closes socket, no automatic retry. Exact header read 16KiB/64 fields with no overread; coalesced first frame preserved. Connect+upgrade one 1–60s deadline.

`SocketConnection` single owner, raw transport message/frame cap configurable 1..1MiB (controls independent 125 bytes). `SendMessage` complete text/binary only; fragmented outbound creation remains separate codec/caller responsibility. `SendControl` explicit ping/pong/close (server empty mask, client fresh 8 hex mask chars), local validation no dispatch; after attempted send failure unknown and closes, no replay. `Receive`/`ReceiveWithCancellation(timeoutMs,token)` returns one event: complete message raw `Payload:bytes`, `fragment` (no partial bytes), `ping`/`pong`/`close` complete control or `idle` only before any frame byte without active fragment/close. Inbound fragmented assembly bounded to configured total bytes and 1024 data frames; immutable first-fragment absolute deadline retained across interleaved control and subsequent calls. Exact mask direction, canonical lengths, header/size before allocation, RSV/opcode/control, UTF8/close payload validated. Partial timeout, cancellation, malformed frame, peer close closes owner; no partial event or automatic pong/close. Caller explicitly responds to ping/close, data refused after close, both close frames close transport; explicit `Close()` may abort. No overlapping concurrent I/O on one owner; no WSS, extensions, remote service authentication, broad platform/production performance claim.

Actual Mac arm64 strict package and consumer plus focused local-policy VM/native1/1 each. Independent Python stdlib RFC6455 peer `WANG_GATE_COMPILER=<frozen wang> python3 -B integration/RunSocketLoopback.py`: 11 actual scenarios per VM/native (9 grouped +2 targeted) both local Wang client and accepted server, exact Bearer digest and wrong auth/duplicate upgrade rejection, coalesced upgrade+masked binary frame and client coalesced unmasked extended-length 130-byte payload, fragmented binary and split UTF8 with interleaved ping/pong, explicit close/mask, idle vs partial timeout and active-fragment absolute deadline, cancellation, wrong accept/mask and malformed noncanonical/overcap header refused before payload. Fresh synthetic keys/masks/tokens, owned subprocesses/temp output cleaned. Compiler SHA256 `c9920faadccf02bb16526f75d3e7483bac4bf053b89dbb042debaea0174c9652`. No external endpoint or TLS/remote auth/cross-platform acceptance. [Bilingual API HTML](docs/API.html) now covers 20 exported functions/methods.

Exact Wang 1.0.10 macOS arm64 compiler SHA-256 `35f2e625b11b2976bb646ea1b2ea1d656bec898b7ce970b9dbd0c335d49573df`. Affected recheck: strict package/consumer, local socket policy VM/native 1/1 each; selected independent client+server happy paths VM/native 2/2 each. The full 11-mode proof remains the prior Wang 1.0.9 run.

## Explicit OS entropy

For verified desktop Wang, use independent fresh `Crypto.SecureRandomBytes(16)` for the client handshake key, check Result and encode raw bytes with `BaseEnc.base64(true).encode(bytes)` (standard padded Base64, no UTF8 coercion). Each client frame uses another fresh 4-byte result encoded by Crypto.HexEncode (8 hex chars); optional bearer independently32 bytes/64 lowercase hex. Failure stops before dispatch; no hidden retry or token logging. See [core entropy contract](https://github.com/neko233-com/wang-mig/blob/777b493dca33bd14e4bc3f81f96747f24d2e8d26/docs/secure-random.md).

## Canonical source / 规范源码

Use dependency key/import alias `Ws` and exact `src/Lib.wang` entry; Git distribution and historical tags unchanged. Actual strict retirement compiler19f2689062bb with CWANG=0 on Mac: ownership clean and 12/12 local synthetic VM tests. No new live service or native/platform claim.
