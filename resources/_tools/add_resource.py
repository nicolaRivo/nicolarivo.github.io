#!/usr/bin/env python3
"""Aggiunge una voce cifrata a resources/vault.json usando solo la chiave pubblica.

Uso: python3 resources/_tools/add_resource.py "Titolo" "/resources/x/" "Descrizione"
Serve il pacchetto `cryptography`. Non richiede la password.
"""
import base64, json, os, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes, serialization

VAULT = Path(__file__).resolve().parents[1] / "vault.json"
INFO = b"nicolarivo-resources-v1"
b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=").decode()
ub64 = lambda s: base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))

def seal(pub, item):
    x, y = ub64(pub["x"]), ub64(pub["y"])
    pk = ec.EllipticCurvePublicNumbers(int.from_bytes(x, "big"), int.from_bytes(y, "big"), ec.SECP256R1()).public_key()
    eph = ec.generate_private_key(ec.SECP256R1())
    shared = eph.exchange(ec.ECDH(), pk)
    key = HKDF(hashes.SHA256(), 32, salt=None, info=INFO).derive(shared)
    iv = os.urandom(12)
    ct = AESGCM(key).encrypt(iv, json.dumps(item, ensure_ascii=False).encode(), None)
    n = eph.public_key().public_numbers()
    return {"epk": {"x": b64(n.x.to_bytes(32, "big")), "y": b64(n.y.to_bytes(32, "big"))}, "iv": b64(iv), "ct": b64(ct)}

if __name__ == "__main__":
    title, url = sys.argv[1], sys.argv[2]
    desc = sys.argv[3] if len(sys.argv) > 3 else ""
    v = json.loads(VAULT.read_text())
    v.setdefault("items", []).append(seal(v["pub"], {"title": title, "url": url, "desc": desc}))
    VAULT.write_text(json.dumps(v, indent=1) + "\n")
    print(f"Aggiunta: {title} ({len(v['items'])} voci)")
