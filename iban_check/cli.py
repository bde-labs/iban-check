import os
import sys


def classify(text):
    if text.endswith(chr(10)):
        text = text[:-1]
    for char in text:
        if not (char == " " or "A" <= char <= "Z" or "a" <= char <= "z" or "0" <= char <= "9"):
            return "bad-char"
    compact = text.replace(" ", "")
    if len(compact) < 2 or not all("A" <= c <= "Z" for c in compact[:2]):
        return "bad-country"
    digits = compact[2:4]
    if len(digits) != 2 or not all("0" <= c <= "9" for c in digits):
        return "bad-check-digits"
    bban = compact[4:]
    if not bban:
        return "empty-bban"
    if len(bban) > 30:
        return "bad-length"
    if not 2 <= int(digits) <= 98:
        return "bad-check-digits"
    expanded = "".join(str(ord(c.upper()) - ord("A") + 10) if "A" <= c.upper() <= "Z" else c for c in compact[4:] + compact[:4])
    return "ok" if int(expanded) % 97 == 1 else "bad-remainder"


def load(path, opener, islink, isfile):
    try:
        if islink(path) or not isfile(path):
            return "unreadable"
        with opener(path, "rb") as stream:
            data = stream.read(257)
    except OSError:
        return "unreadable"
    if len(data) > 256:
        return "too-big"
    if bytes([0]) in data:
        return "unreadable"
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return "unreadable"
    return classify(text)


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        print("usage: iban-check FILE", file=sys.stderr)
        return 2
    result = load(sys.argv[1], open, os.path.islink, os.path.isfile)
    print("ok" if result == "ok" else "error " + result)
    return 0 if result == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
