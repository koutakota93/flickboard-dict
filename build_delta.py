#!/usr/bin/env python3
"""SudachiDict(core)の最新版から、読み付きの名詞を拾って delta.tsv.gz を作る。
行: 読み(ひらがな)<TAB>表記<TAB>コスト(Mozc目盛り)。アプリ側で既存辞書と重複する分は読み込み時に捨てる。"""
import csv, gzip, io, re, sys, urllib.request, zipfile

BASE = "https://d2ej7fkh96fzlu.cloudfront.net/sudachidict-raw/"
get = lambda u: urllib.request.urlopen(u, timeout=120).read()

dates = sorted(set(re.findall(r'(\d{8})/', get(BASE).decode())))
ver = dates[-1]
z = zipfile.ZipFile(io.BytesIO(get(f"{BASE}{ver}/core_lex.zip")))
hira = lambda s: "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)
out = set()
for r in csv.reader(io.TextIOWrapper(z.open("core_lex.csv"), encoding="utf-8")):
    if len(r) < 12 or r[5] != "名詞" or r[6] not in ("固有名詞", "普通名詞"):
        continue
    rd, sf, c = hira(r[11]), r[4], int(r[3])
    if not (2 <= len(rd) <= 16) or sf == rd or c >= 7000 or "\t" in sf:
        continue
    if not all("ぁ" <= ch <= "ゖ" or ch == "ー" for ch in rd):
        continue
    out.add((rd, sf, 6000 + max(c, 0) // 4))
with gzip.open("delta.tsv.gz", "wt", encoding="utf-8", compresslevel=9) as f:
    f.write(f"#{ver}\n")
    for rd, sf, c in sorted(out):
        f.write(f"{rd}\t{sf}\t{c}\n")
open("version.txt", "w").write(ver + "\n")
print(ver, len(out))
