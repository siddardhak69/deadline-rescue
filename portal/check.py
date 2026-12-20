import os
import time
import httpx
requests = httpx.Client(trust_env=False)

base = "http://127.0.0.1:8765"
def auth(name):
    return name, os.environ["DR_" + name.upper()]

for _ in range(45):
    try:
        if requests.get(base + "/records", timeout=2).status_code == 401:
            break
    except (httpx.ConnectError, httpx.ReadError, httpx.TimeoutException):
        pass
    time.sleep(1)
else:
    raise RuntimeError("Login challenge unavailable")

headers = {"X-Rescue": "1"}
def post(route, role="student", **args):
    return requests.post(base + route, auth=auth(role), headers=headers, timeout=10, **args)

def records(role):
    return requests.get(base + "/records", auth=auth(role), timeout=5).json()

r = post("/upload", files={"file": ("sample.txt", b"demo")})
assert r.status_code == 201 and r.json()["deadline_status"] == "ON_TIME", r.text
key = r.json()["id"]
assert not any(x[0] == key for x in records("reviewer")["rows"])
assert post("/recover/" + key, "reviewer").status_code == 404
assert post("/recover/" + key).content == b"demo"
assert post("/recover/" + key, "admin").content == b"demo"
assert any(x[3] == key and x[2] == "Recovery verified" for x in records("admin")["events"])
assert post("/upload", files={"file": ("sample.exe", b"test")}).status_code == 400
print("Portal checks passed")
