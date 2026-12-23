#!/usr/bin/env python3
"""재정 현황(/finance/) 관리자(admins) · 승인 회원(finance_approved) 문서를 서버(Admin SDK 권한)로 관리한다.

Firestore 보안 규칙상 admins/{uid} 는 클라이언트에서 쓸 수 없으므로(콘솔/서버 전용)
이 스크립트는 서비스 계정 키로 REST API를 직접 호출한다(규칙 우회).

사용 예)
  python3 documents/sky-fragrance-site/scripts/finance_admin.py list
  python3 documents/sky-fragrance-site/scripts/finance_admin.py set <uid> [email] [name]
  python3 documents/sky-fragrance-site/scripts/finance_admin.py unset <uid>
  python3 documents/sky-fragrance-site/scripts/finance_admin.py approved-list
  python3 documents/sky-fragrance-site/scripts/finance_admin.py approved-unset <uid>
  python3 documents/sky-fragrance-site/scripts/finance_admin.py auth-users
"""
import base64, json, sys, time, urllib.parse, urllib.request, urllib.error
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding

PROJECT = "sky-fragrance-church"
KEY_PATH = "/workspace/downloads/sky-fragrance-church-firebase-adminsdk-fbsvc-30102e2a51.json"
BASE = f"https://firestore.googleapis.com/v1/projects/{PROJECT}/databases/(default)/documents"
DOCS = BASE


def _b64u(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def token():
    with open(KEY_PATH) as f:
        key = json.load(f)
    now = int(time.time())
    header = {"alg": "RS256", "typ": "JWT"}
    claims = {
        "iss": key["client_email"],
        "scope": "https://www.googleapis.com/auth/cloud-platform https://www.googleapis.com/auth/firebase https://www.googleapis.com/auth/identitytoolkit",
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


def call(method, url, body=None, tok=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": "Bearer " + tok, "Content-Type": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            raw = r.read().decode()
            return json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode()[:800], file=sys.stderr)
        raise SystemExit(1)


def to_fields(d):
    out = {}
    for k, v in d.items():
        if v is None:
            continue
        out[k] = {"stringValue": str(v)}
    return {"fields": out}


def from_doc(doc):
    f = doc.get("fields", {})
    return {k: (list(v.values())[0] if v else "") for k, v in f.items()}


def doc_url(coll, doc_id=None):
    if doc_id is None:
        return f"{BASE}/{coll}"
    return f"{BASE}/{coll}/{urllib.parse.quote(doc_id, safe='')}"


def list_docs(coll, tok):
    out, page = [], None
    while True:
        url = doc_url(coll) + "?pageSize=100" + (("&pageToken=" + urllib.parse.quote(page)) if page else "")
        d = call("GET", url, None, tok)
        out += d.get("documents", [])
        page = d.get("nextPageToken")
        if not page:
            break
    return out


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    tok = token()
    if cmd == "list":
        for d in list_docs("admins", tok):
            print(d["name"].split("/")[-1], from_doc(d))
    elif cmd == "set":
        uid = sys.argv[2]
        email = sys.argv[3] if len(sys.argv) > 3 else ""
        name = sys.argv[4] if len(sys.argv) > 4 else ""
        body = to_fields({"uid": uid, "email": email, "name": name, "role": "admin", "note": "finance admin bootstrap"})
        d = call("PATCH", doc_url("admins", uid), body, tok)
        print("admins/" + uid, "saved:", from_doc(d))
    elif cmd == "unset":
        uid = sys.argv[2]
        call("DELETE", doc_url("admins", uid), None, tok)
        print("admins/" + uid, "deleted")
    elif cmd == "approved-list":
        for d in list_docs("finance_approved", tok):
            print(d["name"].split("/")[-1], from_doc(d))
    elif cmd == "approved-unset":
        uid = sys.argv[2]
        call("DELETE", doc_url("finance_approved", uid), None, tok)
        print("finance_approved/" + uid, "deleted")
    elif cmd == "auth-users":
        d = call("GET", f"https://identitytoolkit.googleapis.com/v1/projects/{PROJECT}/accounts:batchGet?maxResults=100", None, tok)
        for u in d.get("users", []):
            print(u.get("localId"), "|", u.get("email"), "|", u.get("displayName"), "|", [p.get("providerId") for p in u.get("providerUserInfo", [])])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
