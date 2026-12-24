"""Weighted length of X (Twitter) posts, following the twitter-text v3 rules.

Weight 1: code points U+0000-U+10FF, U+2000-U+200D, U+2010-U+201F, U+2032-U+2037.
Weight 2: everything else (CJK, Vietnamese letters U+1EA0-U+1EF9 such as "ậ ế ộ ừ", most emoji).
Each URL counts as 23. Text is NFC-normalised first. Limit for free accounts: 280.

Usage:
    python x_weighted_length.py posts.txt         # posts separated by a line containing only ===
    python x_weighted_length.py - < posts.txt
    python x_weighted_length.py --text "one post"
Exit code 1 if any post is over the limit (use --limit N to change it).
"""
import re
import sys
import unicodedata

URL = re.compile(r"https?://\S+|\b(?:www\.)?[a-z0-9-]+\.(?:com|net|org|io|co|vn|me|ly|be|gl)(?:/\S*)?", re.I)
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF]\uFE0F?(?:\u200D[\U0001F000-\U0001FAFF\u2600-\u27BF]\uFE0F?)*")
ONE = [(0x0000, 0x10FF), (0x2000, 0x200D), (0x2010, 0x201F), (0x2032, 0x2037)]


def weight(text):
    text = unicodedata.normalize("NFC", text.strip())
    n = 23 * len(URL.findall(text))
    text = URL.sub("", text)
    n += 2 * len(EMOJI.findall(text))
    text = EMOJI.sub("", text)
    for ch in text:
        c = ord(ch)
        n += 1 if any(a <= c <= b for a, b in ONE) else 2
    return n


def main():
    if hasattr(sys.stdout, "reconfigure"):  # Windows consoles default to a legacy code page
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(1)
    limit = 280
    if "--limit" in args:
        i = args.index("--limit")
        limit = int(args[i + 1])
        del args[i:i + 2]
    if args[0] == "--text":
        posts = [" ".join(args[1:])]
    else:
        raw = sys.stdin.read() if args[0] == "-" else open(args[0], encoding="utf-8").read()
        posts = [p for p in re.split(r"^===\s*$", raw, flags=re.M) if p.strip()]
    over = False
    for i, p in enumerate(posts, 1):
        w = weight(p)
        flag = "OK" if w <= limit else "OVER"
        over |= w > limit
        first = p.strip().splitlines()[0][:60]
        print(f"{i:>2}  {w:>3}/{limit}  {flag:<4}  {first}")
    sys.exit(1 if over else 0)


if __name__ == "__main__":
    main()
