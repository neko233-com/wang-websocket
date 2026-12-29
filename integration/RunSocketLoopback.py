#!/usr/bin/env python3
"""Independent stdlib RFC6455 peer on disposable loopback; no real credentials."""
import base64
import hashlib
import os
import pathlib
import secrets
import select
import socket
import struct
import subprocess
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
HOST = "fixture.local"
ORIGIN = "https://fixture.example"
PROTOCOL = "game.v1"

def take(sock, n):
    result = bytearray()
    while len(result) < n:
        part = sock.recv(n-len(result))
        if not part:
            raise AssertionError("unexpected peer close")
        result.extend(part)
    return bytes(result)

def head(sock):
    value = bytearray()
    while len(value) < 16384:
        value.extend(take(sock, 1))
        if value.endswith(b"\r\n\r\n"):
            lines = value.decode("ascii").strip().split("\r\n")
            return lines[0], dict((k.lower(), v.strip()) for k, v in (line.split(":",1) for line in lines[1:]))
    raise AssertionError("header cap")

def accept_key(key):
    return base64.b64encode(hashlib.sha1((key+GUID).encode()).digest()).decode()

def request(key, bearer, bad=False):
    return (f"GET /game HTTP/1.1\r\nHost: {HOST}\r\n" + (f"Host: {HOST}\r\n" if bad else "")
            + f"Upgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Key: {key}\r\nOrigin: {ORIGIN}\r\nSec-WebSocket-Protocol: {PROTOCOL}\r\nAuthorization: Bearer {bearer}\r\n\r\n").encode()

def response(key, bad=False):
    accepted = accept_key(key) if not bad else base64.b64encode(secrets.token_bytes(20)).decode()
    return (f"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: {accepted}\r\nSec-WebSocket-Protocol: {PROTOCOL}\r\n\r\n").encode()

def frame(op, data=b"", fin=True, masked=False):
    first = bytes([op | (128 if fin else 0)])
    flag = 128 if masked else 0
    if len(data) < 126:
        length = bytes([flag | len(data)])
    elif len(data) <= 65535:
        length = bytes([flag | 126])+struct.pack("!H",len(data))
    else:
        length = bytes([flag | 127])+struct.pack("!Q",len(data))
    if not masked:
        return first+length+data
    mask = secrets.token_bytes(4)
    return first+length+mask+bytes(x ^ mask[i%4] for i,x in enumerate(data))

def read_frame(sock, expected_mask, expected_key=None):
    a,b=take(sock,2)
    assert a & 0x70 == 0 and a & 0x80
    masked=bool(b&128); assert masked==expected_mask
    n=b&127
    if n==126:
        n=struct.unpack("!H",take(sock,2))[0]; assert n>=126
    elif n==127:
        n=struct.unpack("!Q",take(sock,8))[0]; assert n>=65536
    assert n<=1048576
    mask=take(sock,4) if masked else b""
    if expected_key is not None:
        assert mask.hex()==expected_key
    payload=take(sock,n)
    if masked:
        payload=bytes(x^mask[i%4] for i,x in enumerate(payload))
    return a&15,payload

def closed(sock):
    try:
        assert sock.recv(1)==b""
    except ConnectionResetError:
        pass

def listening():
    sock=socket.socket(); sock.bind(("127.0.0.1",0)); sock.listen(1); sock.settimeout(12); return sock

def execute(base,mode,root):
    bearer=secrets.token_hex(32); key=base64.b64encode(secrets.token_bytes(16)).decode(); masks=[secrets.token_hex(4) for _ in range(3)]
    ready=root/(mode+".ready")
    listener=listening()
    address=f"127.0.0.1:{listener.getsockname()[1]}"
    port=listener.getsockname()[1]
    if mode.startswith("server"):
        listener.close()
    proc=subprocess.Popen(base+[mode,address,str(ready),bearer,key,*masks,HOST],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        if mode.startswith("server"):
            readable,_,_=select.select([proc.stdout],[],[],12)
            if not readable: raise AssertionError("Wang server readiness timed out")
            marker=proc.stdout.readline()
            if marker!=b"READY\n":
                _,err=proc.communicate(timeout=8); raise AssertionError("Wang server readiness failed: "+err.decode(errors="replace"))
            with socket.create_connection(("127.0.0.1",port),timeout=8) as peer:
                peer.settimeout(8)
                req=request(key,secrets.token_hex(32) if mode=="server_bad_auth" else bearer,mode=="server_bad_upgrade")
                if mode in ("server_bad_auth","server_bad_upgrade"):
                    peer.sendall(req); closed(peer)
                else:
                    # Deliver upgrade tail and first frame together, preserving boundary.
                    if mode=="server_good":
                        peer.sendall(req[:37]); peer.sendall(req[37:]+frame(2,b"\x00\xff",False,True))
                    else:
                        peer.sendall(req)
                    status,headers=head(peer); assert status=="HTTP/1.1 101 Switching Protocols"
                    assert headers["sec-websocket-accept"]==accept_key(key) and headers["sec-websocket-protocol"]==PROTOCOL
                    if mode=="server_good":
                        peer.sendall(frame(9,b"\xbe\xef",True,True)+frame(0,b"\x80\x7f",True,True))
                        assert read_frame(peer,False)==(10,b"\xbe\xef")
                        assert read_frame(peer,False)==(2,b"\x00\xff\x80\x7f")
                        peer.sendall(frame(1,b"\xf0\x9f",False,True)+frame(0,b"\x8c\x80",True,True))
                        assert read_frame(peer,False)==(1,b"\xf0\x9f\x8c\x80")
                        peer.sendall(frame(8,b"\x03\xe8",True,True)); assert read_frame(peer,False)==(8,b"\x03\xe8"); closed(peer)
                    elif mode=="server_bad_mask":
                        peer.sendall(frame(2,b"x")); closed(peer)
                    elif mode=="server_bad_length":
                        peer.sendall(bytes([0x82,0xfe,0,1])); closed(peer)
                    elif mode=="server_overcap":
                        peer.sendall(bytes([0x82,0xfe,0x10,0x01])); closed(peer)
                    elif mode=="server_partial":
                        peer.sendall(b"\x82"); closed(peer)
                    elif mode=="server_fragment_deadline":
                        peer.sendall(frame(2,b"partial",False,True)); closed(peer)
                    elif mode=="server_cancel":
                        closed(peer)
                    else: raise AssertionError("unknown server mode")
        else:
            with listener:
                peer,_=listener.accept()
                with peer:
                    peer.settimeout(8); first,headers=head(peer)
                    assert first=="GET /game HTTP/1.1" and headers["host"]==HOST and headers["origin"]==ORIGIN
                    assert headers["sec-websocket-key"]==key and headers["sec-websocket-protocol"]==PROTOCOL and headers["authorization"]=="Bearer "+bearer
                    if mode=="client_bad_accept":
                        peer.sendall(response(key,True)); closed(peer)
                    else:
                        data=bytes([255])+bytes(128)+bytes([128]); peer.sendall(response(key)+frame(2,data))
                        assert read_frame(peer,True,masks[0])==(2,data)
                        peer.sendall(frame(9,b"p")); assert read_frame(peer,True,masks[1])==(10,b"p")
                        assert read_frame(peer,True,masks[2])==(8,b"\x03\xe8"); peer.sendall(frame(8,b"\x03\xe8")); closed(peer)
        out,err=proc.communicate(timeout=12)
        if proc.returncode:
            raise AssertionError(f"Wang {mode} failed: {err.decode(errors='replace')}")
    finally:
        if proc.poll() is None:
            proc.kill(); proc.communicate()
        listener.close()

def main():
    compiler=os.environ.get("WANG_GATE_COMPILER",str(ROOT.parent/"wang"/"target"/"debug"/"wang"))
    modes=["server_good","server_bad_auth","server_bad_upgrade","server_bad_mask","server_bad_length","server_overcap","server_partial","server_cancel","server_fragment_deadline","client_good","client_bad_accept"]
    selected=os.environ.get("WANG_GATE_MODE")
    if selected:
        chosen=selected.split(","); assert all(mode in modes for mode in chosen); modes=chosen
    with tempfile.TemporaryDirectory(prefix="wang-ws-socket-") as directory:
        root=pathlib.Path(directory)
        subprocess.run([compiler,"check","integration/SocketLoopback.wang","--ownership"],cwd=ROOT,check=True,timeout=60)
        subprocess.run([compiler,"build-bin","integration/SocketLoopback.wang","--no-plugins","-o",str(root/"native")],cwd=ROOT,check=True,timeout=90)
        native=root/"native"/"wang-websocket"
        for name,base in [("VM",[compiler,"run","integration/SocketLoopback.wang","--"]),("native",[str(native)])]:
            for mode in modes:
                execute(base,mode,root); print(name,mode,"PASS",flush=True)
if __name__=="__main__":
    main()
