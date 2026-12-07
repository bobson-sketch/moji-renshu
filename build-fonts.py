"""index.html に出てくる字だけのフォントを Google Fonts から取り直す。
Klee One 600（もじ一覧・おてほん）と Zen Maru Gothic 500/700/900（画面の文字）。
使い方: python3 build-fonts.py"""
import re, urllib.parse, urllib.request
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"
s = open("index.html", encoding="utf-8").read()
# 絵文字は端末のフォントで出すので除く
emoji = lambda c: ord(c) >= 0x1F000 or c in "⭐☔⌚⛵"
chars = "".join(sorted(set(c for c in s if ord(c) > 126 and not emoji(c)) | set(chr(i) for i in range(32, 127))))
out = []
for fam, ws in [("Klee One", "600"), ("Zen Maru Gothic", "500;700;900")]:
    url = "https://fonts.googleapis.com/css2?family=" + urllib.parse.quote(fam) + f":wght@{ws}&display=swap&text=" + urllib.parse.quote(chars)
    css = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA})).read().decode()
    for b in re.findall(r"@font-face\s*{(.*?)}", css, re.S):
        w = re.search(r"font-weight:\s*(\d+)", b).group(1)
        u = re.search(r"url\((https://fonts\.gstatic\.com/[^)]+)\)", b).group(1)
        data = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA})).read()
        assert data[:4] == b"wOF2"
        name = fam.replace(" ", "") + f"-{w}.woff2"
        open("fonts/" + name, "wb").write(data)
        out.append(f'@font-face{{font-family:"{fam}";font-style:normal;font-weight:{w};font-display:swap;src:url({name}) format("woff2")}}')
        print(name, len(data), "bytes")
assert len(out) == 4
open("fonts/fonts.css", "w").write("\n".join(out) + "\n")
print(f"{len(chars)} 字でフォントを作り直した")
