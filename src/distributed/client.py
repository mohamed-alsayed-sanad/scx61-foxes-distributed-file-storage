"""
Client Module
Team member: Mohamed Ashraf Othman

Supports file upload, download, search and deletion
through HTTP requests to the distributed storage server.

Usage:
    python client.py upload example.txt
    python client.py download example.txt
    python client.py search example
    python client.py delete example.txt
"""

import os, sys, requests
from urllib.parse import quote
API = os.getenv("API_URL", "http://127.0.0.1:5000")

def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("upload", "download", "search", "delete"):
        sys.exit("usage: client.py upload|download|search|delete <path or name>")
    cmd, arg = sys.argv[1:]
    if cmd == "upload":
        with open(arg, "rb") as f: r = requests.post(API + "/upload", files={"file": f})
    elif cmd == "search": r = requests.get(API + "/files", params={"q": arg})
    elif cmd == "delete": r = requests.delete(f"{API}/files/{quote(arg)}")
    else: r = requests.get(f"{API}/download/{quote(arg)}")
    if not r.ok: sys.exit(f"error {r.status_code}: {r.text}")
    if cmd == "download":
        with open(os.path.basename(arg), "wb") as f: f.write(r.content)
        print("saved", os.path.basename(arg))
    else: print(r.text)

if __name__ == "__main__":
    main()
