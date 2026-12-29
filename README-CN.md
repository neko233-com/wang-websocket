# wang-websocket

[English](README.md) | 简体中文

纯 Wang 的 RFC6455 有界帧与消息编解码。不是网络客户端或服务端。
支持 16-byte 握手 key 校验及 AcceptKey，合法 mask XOR、canonical
长度字段、控制帧、掩码方向、关闭码和 UTF-8 校验。
消息状态机支持分片及交错控制帧，异常后不再使用错误状态。
默认最大帧/消息 16 MiB，允许自定义更小上限，
Consumed 为 hex 字符数量，输入由调用方收集完整帧后交给状态解码器。

客户端每帧掩码必须由调用方提供新鲜不可预测的 4 字节随机值。
不生成随机数、不处理 HTTP Upgrade、TLS、扩展协商或网络收发，
不自动回复控制帧。Ping/Pong/Close 辅助函数编码不带 mask 的服务端帧。

2026-12-28，Apple Silicon Wang 1.0.9 release 的 VM / Native
定向测试各 7/7 通过，native 无 unsupported。包括 RFC golden、
125/126、65536 字节边界、异常长度、掩码、控制帧、关闭码及 UTF-8
分片验证。未进行真实 WebSocket 连接、TLS、WBC 或跨平台测试。


2026-12-29：旧声明迁移到 `const`；当前 Mac arm64 编译器严格 VM/native 各 7/7。
