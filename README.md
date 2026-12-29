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
validate HTTP upgrade headers, perform a WebSocket HTTP upgrade, connect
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
