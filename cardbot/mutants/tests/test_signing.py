"""R9.8: подписанные ссылки — TTL, подделка, перебор."""

from cardbot.signing import derive_key, sign, verify

KEY = derive_key("test-bot-token")
NOW = 1_800_000_000.0


def test_roundtrip():
    token = sign("showcase:42", KEY, ttl=3600, now=NOW)
    assert verify(token, KEY, now=NOW + 100) == "showcase:42"


def test_expired_rejected():
    token = sign("showcase:42", KEY, ttl=3600, now=NOW)
    assert verify(token, KEY, now=NOW + 3601) is None
    # ровно на границе ещё валидна
    assert verify(token, KEY, now=NOW + 3600) == "showcase:42"


def test_tampered_payload_rejected():
    token = sign("showcase:42", KEY, ttl=3600, now=NOW)
    parts = token.split(".")
    # подменяем payload на другой item_id — подпись не сойдётся
    import base64

    forged_payload = base64.urlsafe_b64encode(b"showcase:1").decode().rstrip("=")
    forged = f"{forged_payload}.{parts[1]}.{parts[2]}"
    assert verify(forged, KEY, now=NOW) is None


def test_tampered_signature_rejected():
    token = sign("showcase:42", KEY, ttl=3600, now=NOW)
    assert verify(token[:-2] + "xx", KEY, now=NOW) is None


def test_wrong_key_rejected():
    token = sign("showcase:42", KEY, ttl=3600, now=NOW)
    assert verify(token, derive_key("another-token"), now=NOW) is None


def test_garbage_rejected():
    assert verify("not-a-token", KEY, now=NOW) is None
    assert verify("a.b", KEY, now=NOW) is None
    assert verify("a.b.c.d", KEY, now=NOW) is None
    assert verify("", KEY, now=NOW) is None


def test_no_predictable_paths():
    """Два item подряд не дают предсказуемой структуры: подписи разные."""
    t1 = sign("showcase:1", KEY, ttl=3600, now=NOW)
    t2 = sign("showcase:2", KEY, ttl=3600, now=NOW)
    sig1, sig2 = t1.split(".")[2], t2.split(".")[2]
    assert sig1 != sig2
