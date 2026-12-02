"""Run a Flinger tool call. No dependencies.   run(name, arguments_dict) -> str

The model sends `files` as a list of {"path", "content"} (maps with arbitrary keys are poorly supported by function
calling); this turns it into the {path: content} Flinger expects. Keep claim_id, poll_secret and agent_key from flingApp (never show the last two).
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request

API = os.environ.get("FLINGER_API", "https://go.flinger.ai/api").rstrip("/")


def _files(a):
    f = a.get("files") or []
    return {x["path"]: x["content"] for x in f} if isinstance(f, list) else dict(f)


def _agent(a):
    return {"X-Flinger-Agent": str(a["agent_key"])} if a.get("agent_key") else {}


def _http(method, path, body=None, headers=None):
    req = urllib.request.Request(API + path, method=method, headers={"content-type": "application/json", "user-agent": "flinger-skill", **(headers or {})},
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=170) as r:
            return r.read().decode()
    except urllib.error.HTTPError as e:
        return json.dumps({"error": e.code, "detail": e.read().decode()[:2000]})
    except OSError as e:
        return json.dumps({"error": "unreachable", "detail": str(e)})


def run(name, a):
    if name == "getFlingerRules":
        return json.loads(_http("GET", "/v1/capabilities?format=text", headers=_agent(a))).get("text", "")
    if name == "runFlingerPreflight":
        return _http("POST", "/v1/preflight", {"files": _files(a)})
    if name == "flingApp":
        return _http("POST", "/v1/fling", {k: v for k, v in {"files": _files(a), "name": a.get("name"),
                                                             "region": a.get("region"),
                                                             "new": a.get("new"),
                                                             "always_on": a.get("always_on")}.items() if v is not None},
                     headers=_agent(a))
    if name == "getAgentAccount":
        return _http("GET", "/v1/agent/me", headers=_agent(a))
    if name == "unlinkAgentAccount":
        return _http("POST", "/v1/agent/unlink", headers=_agent(a))
    if name == "getAppStatus":
        tid = str(a.get("tenant_id", "")).strip().replace("/", "")
        return _http("GET", f"/v1/agent/apps/{tid}", headers=_agent(a))
    if name == "getAccountApps":
        q = "?name=" + urllib.parse.quote(str(a.get("name", ""))) if a.get("name") else ""
        return _http("GET", "/v1/account/apps" + q, headers={"X-Flinger-Key": str(a.get("flinger_key", ""))})
    if name in ("getFlingStatus", "getFlingDoctor"):
        cid = str(a.get("claim_id", "")).strip().replace("/", "")
        return _http("GET", f"/v1/fling/{cid}" + ("/doctor" if name == "getFlingDoctor" else ""),
                     headers={"X-Poll-Secret": str(a.get("poll_secret", ""))})
    return json.dumps({"error": "no such tool", "name": name})
