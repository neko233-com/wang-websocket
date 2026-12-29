# wang-websocket

English | [简体中文](README-CN.md)

Bounded RFC 6455 handshake-key and frame/message codec written in Wang, for use
with a caller-owned transport. This is **not** a socket client or server.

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
perform socket-level WebSocket HTTP upgrades, connect
to servers, negotiate extensions, handle TLS or automatically reply to control
frames. Ping/Pong/Close convenience encoders produce unmasked frames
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

[Generated bilingual API HTML](docs/API.html) covers all 12 exported
functions. Regenerate from source: `wang run tools/GenerateApi.wang`.

Strict ownership follow-up: fragmented frame and poison-state mutation reside inside the single-owner MessageDecoder. Public wrapper unchanged. Strict package and frame consumer checks pass; 7 affected frame/reassembly VM/native tests each. Prior separate 4 handshake tests not rerun in this owner-only stage.
