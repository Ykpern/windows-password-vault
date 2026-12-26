"""Credential lifecycle audit without exposing stored values."""

import hashlib
import hmac
import secrets

def analyze(data):
    # Digests stay in process; only names and lifecycle states enter the report.
    key=secrets.token_bytes(32)
    def fingerprint(value):
        return hmac.new(key,value.encode(),hashlib.sha256).digest()
    entries=dict(data["entries"])
    old={name:fingerprint(value) for name,value in entries.items()}
    changes=[]
    for name,value in data["rotation"].items():
        previous=old.get(name)
        current=fingerprint(value)
        changes.append({"entry":name,"state":"created" if previous is None else
                         ("unchanged" if hmac.compare_digest(previous,current) else "rotated")})
        entries[name]=value
    groups={}
    for name,value in entries.items():
        groups.setdefault(fingerprint(value),[]).append(name)
    return {"rotation":changes,"entry_count":len(entries),
            "reuse_groups":[sorted(names) for names in groups.values() if len(names)>1]}
