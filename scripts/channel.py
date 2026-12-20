"""List a YouTube channel's shorts: newest first, with views, length and upload date, plus the biggest recent ones.

python3 channel.py <channel url or @handle> [--newest 30] [--dates 12] [--out channel.txt]

The /shorts tab is listed newest first. Views and length come in one fast pass; upload dates need one request per
video, so they are fetched only for the top --dates by views. The output marks which of the newest shorts are the
biggest, because the blueprint should be a RECENT hit (what works now), not the all-time top.
"""
import argparse, subprocess, sys


def run(args):
    return subprocess.run(["yt-dlp", *args], capture_output=True, text=True).stdout


ap = argparse.ArgumentParser()
ap.add_argument("channel")
ap.add_argument("--newest", type=int, default=30)
ap.add_argument("--dates", type=int, default=12)
ap.add_argument("--out")
a = ap.parse_args()
ch = a.channel.strip()
if ch.startswith("@"):
    ch = "https://www.youtube.com/" + ch
if "/shorts" not in ch:
    ch = ch.rstrip("/") + "/shorts"

rows = []
for line in run(["--flat-playlist", "--playlist-end", str(a.newest), "--print", "%(id)s|%(view_count)s|%(duration)s|%(title)s", ch]).splitlines():
    p = line.split("|", 3)
    if len(p) == 4:
        rows.append({"id": p[0], "views": int(p[1]) if p[1].isdigit() else 0, "dur": p[2], "title": p[3], "rank_new": len(rows) + 1})
if not rows:
    sys.exit(f"No shorts listed for {ch}. Check the handle, and that yt-dlp is installed (brew install yt-dlp).")

name = run(["--flat-playlist", "--playlist-items", "1", "--print", "%(playlist_title)s", ch]).strip()
top = sorted(rows, key=lambda r: -r["views"])
for r in top[: a.dates]:
    got = run(["--skip-download", "--print", "%(upload_date)s|%(duration)s", "--", r["id"]]).strip().split("|")
    r["date"] = got[0]
    if len(got) > 1 and got[1] not in ("", "NA"):
        r["dur"] = got[1]

lines = [f"Channel: {name}  ({ch})", "", "Biggest of the newest {} (the blueprint candidates):".format(len(rows))]
for r in top[: a.dates]:
    lines.append(f"  {r.get('date', '?'):8}  {r['views'] / 1e6:6.1f}M  {r['dur']:>5}s  #{r['rank_new']:<3} {r['id']}  {r['title']}")
lines += ["", "Newest first:"]
for r in rows:
    lines.append(f"  #{r['rank_new']:<3} {r['views'] / 1e6:6.1f}M  {r['id']}  {r['title']}")
text = "\n".join(lines)
print(text)
if a.out:
    open(a.out, "w").write(text + "\n")
