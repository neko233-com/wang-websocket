# wang-websocket

[English](README.md) | 简体中文

纯 Wang 的 RFC6455 有界帧与消息编解码，并提供可选的可信本机回环客户端/接收式服务端连接。纯编解码仍可独立使用。
支持 16-byte 握手 key 校验及 AcceptKey，合法 mask XOR、canonical
长度字段、控制帧、掩码方向、关闭码和 UTF-8 校验。
消息状态机支持分片及交错控制帧，异常后不再使用错误状态。
默认最大帧/消息 16 MiB，允许自定义更小上限，
Consumed 为 hex 字符数量，输入由调用方收集完整帧后交给状态解码器。

客户端每帧掩码必须由调用方提供新鲜不可预测的 4 字节随机值。
纯编解码阶段不生成随机数、不处理 TLS、扩展协商或网络收发，
不自动回复控制帧。Ping/Pong/Close 辅助函数编码不带 mask 的服务端帧。

2026-12-28，Apple Silicon Wang 1.0.9 release 的 VM / Native
定向测试各 7/7 通过，native 无 unsupported。包括 RFC golden、
125/126、65536 字节边界、异常长度、掩码、控制帧、关闭码及 UTF-8
分片验证。未进行真实 WebSocket 连接、TLS、WBC 或跨平台测试。


2026-12-29：旧声明迁移到 `const`；当前 Mac arm64 编译器严格 VM/native 各 7/7。


2026-12-29：新增严格 HTTP Upgrade 请求/101 响应校验 codec；限制 16KiB/64 字段，明确可信目标/Host/Origin、子协议；拒绝重复/折行/正文 framing、扩展和错误 key。Mac arm64 新增 4/4 VM/native，旧帧测试各 7/7；本机调用方自有 TCP 验证 Upgrade 后掩码 Hello。无完整传输/TLS/跨平台生产结论；双语 API HTML 自动生成。

严格所有权修正：分片缓冲和失效状态均由单所有者 MessageDecoder 自身管理，公开调用形式不变。严格包及帧调用者检查通过，受影响帧/组装 VM/Native 各 7 项；此前 4 项握手测试在此次所有权阶段未重跑。

新增可信回环连接：`ConnectLocalClient`/`AcceptLocalServer` 明确目标、Host、Origin、子协议和可选 bearer 摘要，严格 16KiB HTTP 首部边界并保留同包后续帧。客户端 nonce、32 字节 bearer 和每帧 mask 的安全随机值由调用方提供，不宣称实现安全随机源、恒时鉴权或 TLS。`SocketConnection` 单所有者，1..1MiB 原始二进制/文本上限，控制帧独立 125 字节；接收分片首帧绝对期限不可延长（最多1024数据帧），支持取消、空闲与部分读取超时区分、明确 ping/pong/close、发送未知结果关连接且不自动重放。出站只支持完整数据帧；控制回复由应用明确发送。实际本机独立 Python RFC6455 对端 VM/Native 各 11 场景通过，含双角色、正确/错误认证、首部后连帧、二进制/UTF8分片、掩码、超时/取消/关闭和超长/不规范长度拒绝。仅本机可信回环验证，无远程 TLS/认证或全平台生产结论。

Exact Wang 1.0.10 macOS arm64 compiler SHA-256 `35f2e625b11b2976bb646ea1b2ea1d656bec898b7ce970b9dbd0c335d49573df`. 受影响范围复验：严格包和调用者、本地 socket 策略 VM/native 各 1/1、独立客户端和服务端成功路径 VM/native 各 2/2。完整 11 模式仍为此前 Wang 1.0.9 验证。

## 显式操作系统安全随机数

当前已验证桌面 Wang：握手 key 独立16字节 Crypto.SecureRandomBytes，检查 Result 后 BaseEnc.base64(true).encode(bytes) 标准带填充 Base64、不转 UTF8；每个客户端帧独立新鲜4字节 Crypto.HexEncode 得8位 hex，可选 bearer 另独立32字节/64位小写 hex。熵失败未派发，不自动重试或记录。

## Canonical source / 规范源码

Use dependency key/import alias `Ws` and exact `src/Lib.wang` entry; Git distribution and historical tags unchanged. Actual strict retirement compiler19f2689062bb with CWANG=0 on Mac: ownership clean and 12/12 local synthetic VM tests. No new live service or native/platform claim.
