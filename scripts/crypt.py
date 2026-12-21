"""data.enc.json 암호화/복호화 (앱의 WebCrypto 형식과 호환: PBKDF2-SHA256 + AES-256-GCM).

  python3 scripts/crypt.py decrypt   # data.enc.json -> private/data.json
  python3 scripts/crypt.py encrypt   # private/data.json -> data.enc.json

비밀번호는 환경변수 MONEY_PLAN_PASS 에서 읽습니다. private/ 는 커밋되지 않습니다.
필요: pip install cryptography
"""
import base64, datetime, json, os, secrets, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENC, PLAIN = os.path.join(ROOT, "data.enc.json"), os.path.join(ROOT, "private", "data.json")

def key(pw, salt, it):
    return PBKDF2HMAC(algorithm=SHA256(), length=32, salt=salt, iterations=it).derive(pw.encode())

def main():
    pw = os.environ.get("MONEY_PLAN_PASS")
    if not pw or len(sys.argv) != 2 or sys.argv[1] not in ("decrypt", "encrypt"):
        sys.exit(__doc__)
    if sys.argv[1] == "decrypt":
        f = json.load(open(ENC, encoding="utf-8"))
        d = base64.b64decode
        try:
            pt = AESGCM(key(pw, d(f["salt"]), f["it"])).decrypt(d(f["iv"]), d(f["ct"]), None)
        except Exception:
            sys.exit("복호화 실패: 비밀번호를 확인하세요.")
        d_ = os.path.dirname(PLAIN)
        os.makedirs(d_, mode=0o700, exist_ok=True)
        os.chmod(d_, 0o700)  # 평문은 소유자만 읽도록
        fd = os.open(PLAIN, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(json.loads(pt), fh, ensure_ascii=False, indent=1)
        print("->", PLAIN, "(updated", f.get("updated"), ")")
    else:
        o = json.load(open(PLAIN, encoding="utf-8"))
        salt, iv, it = secrets.token_bytes(16), secrets.token_bytes(12), 310000
        ct = AESGCM(key(pw, salt, it)).encrypt(iv, json.dumps(o, ensure_ascii=False).encode(), None)
        e = lambda b: base64.b64encode(b).decode()
        now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        json.dump({"v": 1, "it": it, "salt": e(salt), "iv": e(iv), "ct": e(ct), "updated": now},
                  open(ENC, "w", encoding="utf-8"))
        print("->", ENC, "(updated", now, ")")

if __name__ == "__main__":
    main()
