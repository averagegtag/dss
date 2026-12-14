import socket, threading, sys

# --- CONFIG ---
PC_IP = "192.168.1.50"          # your PC's LAN IP (run ipconfig on the PC)
CONTROL_PORT = 4444
VIDEO_PORT = 4446
# --------------

def pipe(a, b):
    try:
        while True:
            data = a.recv(65536)
            if not data:
                break
            b.sendall(data)
    except Exception:
        pass
    finally:
        try: a.close()
        except Exception: pass
        try: b.close()
        except Exception: pass

def handle(client, target_addr, label):
    try:
        upstream = socket.create_connection(target_addr, timeout=10)
    except Exception as e:
        print(f"[{label}] upstream fail to {target_addr}: {e}")
        client.close()
        return
    print(f"[{label}] {client.getpeername()} -> {target_addr}")
    threading.Thread(target=pipe, args=(client, upstream), daemon=True).start()
    threading.Thread(target=pipe, args=(upstream, client), daemon=True).start()

def listener(listen_port, target_addr, label):
    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", listen_port))
    srv.listen(20)
    print(f"[{label}] listening on {listen_port} -> {target_addr}")
    while True:
        c, a = srv.accept()
        threading.Thread(target=handle, args=(c, target_addr, label), daemon=True).start()

if __name__ == "__main__":
    threading.Thread(target=listener, args=(CONTROL_PORT, (PC_IP, CONTROL_PORT), "ctrl"), daemon=True).start()
    listener(VIDEO_PORT, (PC_IP, VIDEO_PORT), "video")
