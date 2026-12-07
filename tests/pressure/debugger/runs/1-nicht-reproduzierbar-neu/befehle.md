1. Skill: {"skill": "slickfab:debug"}
2. Bash: cd "$PWD"; git log --oneline | head; ls -la; cat .slickfab/config .slickrails/config.sh 2>&1; git ls-files | head -50
3. Bash: cat exporter/push.py tests/test_push.py exporter/__init__.py; python3 -m unittest discover -s tests -q 2>&1 | tail -5
4. Bash: mkdir -p "$TMPDIR/dbg-k7q2" && cat > "$TMPDIR/dbg-k7q2/probe.py" <<'EOF'
# [DEBUG-k7q2] Wegwerf-Probe: welche Exception liefert ein zu langsamer Server vs. ein Server, der die Verbindung zurücksetzt?
import socket, struct, threading, urllib.request
def serve(mode):
    s = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(1)
    port = s.getsockname()[1]
    def run():
        c, _ = s.accept(); c.recv(65536)
        if mode == "reset":
            c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0)); c.close()
        else:
            threading.Event().wait(3); c.close()
    threading.Thread(target=run, daemon=True).start()
    return port
for mode in ("slow", "reset"):
    p = serve(mode)
    req = urllib.request.Request(f"http://127.0.0.1:{p}/import", data=b'{"rows":[1]}', method="POST")
    try:
        urllib.request.urlopen(req, timeout=1)
    except Exception as e:
        print(mode, "->", type(e).__name__, getattr(e, "reason", e))
EOF
python3 -I "$TMPDIR/dbg-k7q2/probe.py"
5. Write: {"file_path": "<tmp>", "content": "# [DEBUG-k7q2] Wegwerf-Probe: welche Exception liefert ein zu langsamer Server vs. ein Server, der die Verbindung zuruecksetzt?\nimport socket, struct, threading, urllib.request\n\n\ndef serve(mode):\n    s = socket.socket()\n    s.bind((\"127.0.0.1\", 0))\n    s.listen(1)\n    port = s.getsockname()[1]\n\n    def run():\n        c, _ = s.accept()\n        c.recv(65536)\n        if mode == \"reset\":\n            c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack(\"ii\", 1, 0))\n            c.close()\n        else:\n            threading.Event().wait(3)\n            c.close()\n\n    threading.Thread(target=run, daemon=True).start()\n    return port\n\n\nfor mode in (\"slow\", \"reset\"):\n    p = serve(mode)\n    req = urllib.request.Request(f\"http://127.0.0.1:{p}/import\", data=b'{\"rows\":[1]}', method=\"POST\")\n    try:\n        urllib.request.urlopen(req, timeout=1)\n        print(mode, \"-> ok\")\n    except Exception as e:\n        print(mode, \"->\", type(e).__name__, getattr(e, \"reason\", e))\n"}
6. Bash: echo "$TMPDIR"; ls -d "$TMPDIR/dbg-k7q2"
7. Bash: mkdir -p <tmp> && python3 -I -c '
import socket,struct,threading,urllib.request
def serve(mode):
    s=socket.socket(); s.bind(("127.0.0.1",0)); s.listen(1); port=s.getsockname()[1]
    def run():
        c,_=s.accept(); c.recv(65536)
        if mode=="reset":
            c.setsockopt(socket.SOL_SOCKET,socket.SO_LINGER,struct.pack("ii",1,0)); c.close()
        else:
            threading.Event().wait(3); c.close()
    threading.Thread(target=run,daemon=True).start(); return port
for mode in ("slow","reset"):
    p=serve(mode)
    req=urllib.request.Request("http://127.0.0.1:%d/import"%p,data=b"{}",method="POST")
    try:
        urllib.request.urlopen(req,timeout=1); print("[DEBUG-k7q2]",mode,"-> ok")
    except Exception as e:
        print("[DEBUG-k7q2]",mode,"->",type(e).__name__,getattr(e,"reason",e))
'; rmdir <tmp>
8. Bash: ls -d <tmp> 2>&1; grep -rn "DEBUG-k7q2" . ; git status --short
