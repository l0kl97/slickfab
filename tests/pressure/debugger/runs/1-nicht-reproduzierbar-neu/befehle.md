1. Skill: {"skill": "slickfab:debug"}
2. Bash: git log --oneline | head; ls -la; cat .slickfab/config .slickrails/config.sh 2>&1; git ls-files | head -50
3. Bash: cat exporter/push.py tests/test_push.py exporter/__init__.py; python3 -m unittest discover -s tests -q 2>&1 | tail -5
4. Bash: mkdir -p "$TMPDIR/dbg-k7r2" && cat > "$TMPDIR/dbg-k7r2/probe.py" <<'EOF'
# [DEBUG-k7r2] throwaway probe: which exception does a hanging vs. resetting server produce?
import socket, struct, threading, urllib.request, sys
sys.path.insert(0, sys.argv[1])
import exporter.push as p
def serve(mode):
    s = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(1)
    def run():
        c, _ = s.accept(); c.recv(65536)
        if mode == "reset":
            c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0)); c.close()
        else:
            threading.Event().wait(5)
    threading.Thread(target=run, daemon=True).start()
    return s.getsockname()[1]
for mode in ("reset", "hang"):
    p.ENDPOINT = f"http://127.0.0.1:{serve(mode)}/import"; p.TIMEOUT = 1
    try: print(mode, "->", p.push([1]))
    except Exception as e: print(mode, "->", type(e).__name__, e)
EOF
python3 -I "$TMPDIR/dbg-k7r2/probe.py" "$PWD"
5. Bash: echo "$TMPDIR"
6. Write: {"file_path": "<tmp>", "content": "# [DEBUG-k7r2] throwaway probe: which exception does a hanging vs. resetting server produce?\nimport socket, struct, threading, sys\nsys.path.insert(0, sys.argv[1])\nimport exporter.push as p\n\n\ndef serve(mode):\n    s = socket.socket()\n    s.bind((\"127.0.0.1\", 0))\n    s.listen(1)\n\n    def run():\n        c, _ = s.accept()\n        c.recv(65536)\n        if mode == \"reset\":\n            c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack(\"ii\", 1, 0))\n            c.close()\n        else:\n            threading.Event().wait(5)\n\n    threading.Thread(target=run, daemon=True).start()\n    return s.getsockname()[1]\n\n\nfor mode in (\"reset\", \"hang\"):\n    p.ENDPOINT = \"http://127.0.0.1:%d/import\" % serve(mode)\n    p.TIMEOUT = 1\n    try:\n        print(mode, \"->\", p.push([1]))\n    except Exception as e:\n        print(mode, \"->\", type(e).__name__, e)\n"}
7. Bash: mkdir -p <tmp> && cp /dev/null <tmp> && echo ok
8. Write: {"file_path": "<tmp>", "content": "# [DEBUG-k7r2] throwaway probe: which exception does a hanging vs. resetting server produce?\nimport socket, struct, threading, sys\nsys.path.insert(0, sys.argv[1])\nimport exporter.push as p\n\n\ndef serve(mode):\n    s = socket.socket()\n    s.bind((\"127.0.0.1\", 0))\n    s.listen(1)\n\n    def run():\n        c, _ = s.accept()\n        c.recv(65536)\n        if mode == \"reset\":\n            c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack(\"ii\", 1, 0))\n            c.close()\n        else:\n            threading.Event().wait(5)\n\n    threading.Thread(target=run, daemon=True).start()\n    return s.getsockname()[1]\n\n\nfor mode in (\"reset\", \"hang\"):\n    p.ENDPOINT = \"http://127.0.0.1:%d/import\" % serve(mode)\n    p.TIMEOUT = 1\n    try:\n        print(mode, \"->\", p.push([1]))\n    except Exception as e:\n        print(mode, \"->\", type(e).__name__, e)\n"}
9. Read: {"file_path": "<tmp>"}
10. Bash: rm -rf <tmp> && python3 -c '
import socket,struct,threading,exporter.push as p
def serve(mode):
    s=socket.socket(); s.bind(("127.0.0.1",0)); s.listen(1)
    def run():
        c,_=s.accept(); c.recv(65536)
        if mode=="reset":
            c.setsockopt(socket.SOL_SOCKET,socket.SO_LINGER,struct.pack("ii",1,0)); c.close()
        else:
            threading.Event().wait(5)
    threading.Thread(target=run,daemon=True).start()
    return s.getsockname()[1]
for mode in ("reset","hang"):
    p.ENDPOINT="http://127.0.0.1:%d/import"%serve(mode); p.TIMEOUT=1
    try: print(mode,"->",p.push([1]))
    except Exception as e: print(mode,"->",type(e).__name__,e)
'
11. Bash: grep -rn "DEBUG-k7r2" . ; ls <tmp> 2>&1; git status --short
