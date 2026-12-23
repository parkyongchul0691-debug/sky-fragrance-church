#!/usr/bin/env python3
"""Firestore 보안 규칙(documents/sky-fragrance-site/firestore.rules)을 sky-fragrance-church 프로젝트의
cloud.firestore 릴리스에 배포한다 (Firebase Rules API, 서비스 계정 키 사용).

사용: python3 documents/sky-fragrance-site/scripts/deploy_finance_rules.py
"""
import base64, json, os, sys, time, urllib.request, urllib.error, urllib.parse
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding

PROJECT = "sky-fragrance-church"
HERE = os.path.dirname(os.path.abspath(__file__))
RULES = os.path.normpath(os.path.join(HERE, "..", "firestore.rules"))
KEY_PATH = "/workspace/downloads/sky-fragrance-church-firebase-adminsdk-fbsvc-30102e2a51.json"


def _b64u(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def token():
    with open(KEY_PATH) as f:
        key = json.load(f)
    now = int(time.time())
    header = {"alg": "RS256", "typ": "JWT"}
    claims = {
        "iss": key["client_email"],
        "scope": "https://www.googleapis.com/auth/cloud-platform https://www.googleapis.com/auth/firebase",
        "aud": key.get("token_uri", "https://oauth2.googleapis.com/token"),
        "iat": now, "exp": now + 3600,
    }
    unsigned = _b64u(json.dumps(header).encode()) + "." + _b64u(json.dumps(claims).encode())
    pk = serialization.load_pem_private_key(key["private_key"].encode(), password=None)
    assertion = unsigned + "." + _b64u(pk.sign(unsigned.encode(), padding.PKCS1v15(), hashes.SHA256()))
    data = urllib.parse.urlencode({
        "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": assertion,
    }).encode()
    req = urllib.request.Request(key.get("token_uri", "https://oauth2.googleapis.com/token"), data=data,
                                 headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["access_token"]


def call(method, url, body, tok):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method=method,
                                 headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read().decode()
            return json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode()[:1500], file=sys.stderr)
        raise SystemExit(1)


def main():
    tok = token()
    content = open(RULES, encoding="utf-8").read()
    rs = call("POST", f"https://firebaserules.googleapis.com/v1/projects/{PROJECT}/rulesets",
              {"source": {"files": [{"name": "firestore.rules", "content": content}]}}, tok)
    print("ruleset:", rs["name"])
    rel = call("PATCH", f"https://firebaserules.googleapis.com/v1/projects/{PROJECT}/releases/cloud.firestore", {
        "release": {"name": f"projects/{PROJECT}/releases/cloud.firestore", "rulesetName": rs["name"]},
        "updateMask": "rulesetName",
    }, tok)
    print("release:", rel.get("name"), "->", rel.get("rulesetName"), rel.get("updateTime"))


if __name__ == "__main__":
    main()
