def _extract_text(payload: object) -> str:
    if payload is None:
        return ""
    if isinstance(payload, str):
        return payload
    if isinstance(payload, dict):
        if isinstance(payload.get("data"), dict):
            nested = payload.get("data")
        else:
            nested = payload
        return (
            nested.get("textResponse")
            or nested.get("response")
            or nested.get("content")
            or nested.get("token")
            or ""
        )
    return ""

test_cases = [
    ({"textResponse": "hello"}, "hello"),
    ({"response": "world"}, "world"),
    ({"content": "!"}, "!"),
    ({"token": " "}, " "),
    ({"data": {"token": "x"}}, "x"),
    ("raw_string", "raw_string"),
    ({}, ""),
    (None, ""),
]

for inp, out in test_cases:
    assert _extract_text(inp) == out
print("Server logic: All AI Base Stream formats parsed perfectly locally.")
