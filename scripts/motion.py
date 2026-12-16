#!/usr/bin/env python3
"""Search, inspect and export the bundled motion library. Python 3.9+."""
import argparse
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1] / "assets" / "motions"


def asset(name):
    path = (ROOT / name).resolve()
    if ROOT not in path.parents or not path.is_file():
        raise ValueError(f"资源路径不在库中或文件缺失 {name}")
    return path


def read(name):
    return json.loads(asset(name).read_text(encoding="utf-8"))


def catalog():
    for row in read("动作分组.json"):
        group = read(row["index"])
        gid, title, cast = row["id"], row["title"], row["cast"]
        base = f"{gid}_{title}/{title}"
        if group["title"] != title or group["fps"] != 24:
            raise ValueError(f"{gid} 索引与分组不符")
        for c in group["clips"]:
            first, last = c["span"]
            files = [c["file"]]
            if c.get("fileB"):
                files.append(c["fileB"])
            files.extend(c.get("otherFiles", []))
            key = gid + "-" + c["id"]
            if len(files) != len(cast):
                raise ValueError(f"{key} 缺角色轨")
            yield dict(id=key, group=title, name=c["name"], cast=cast, tags=c["tags"],
                       span=c["span"], fps=24, frames=last-first+1, focus=c["focus"],
                       beats=c["beats"], note=c["note"], use=c["use"], tracks=dict(zip(cast, files)),
                       doc=group["doc"], movie=base+"_动作预览.mp4",
                       front=base+"_正面连排.mp4" if (ROOT/(base+"_正面连排.mp4")).is_file() else None,
                       glb=base+"_联排.glb" if (ROOT/(base+"_联排.glb")).is_file() else None)


def select(data, key):
    key = key.strip().strip("《》")
    m = re.fullmatch(r"(\d{1,2})(?:-(\d{1,2}))?", key)
    if m:
        key = m[1].zfill(2) + "-" + (m[2] or "00").zfill(2)
    hits = [r for r in data if r["id"] == key or
            (r["id"].endswith("-00") and r["group"] == key) or r["name"] == key]
    if len(hits) != 1:
        ids = ", ".join(r["id"] for r in hits)
        raise ValueError(f"名称有多个匹配，请用编号 {ids}" if hits else f"未找到 {key}，请用 list 检索")
    return hits[0]


def summary(r):
    return f'{r["id"]}  {r["group"]} · {r["name"]}  {len(r["cast"])}人  {r["frames"]}帧  {" / ".join(r["tags"])}'


def find(data, args):
    result = []
    for r in data:
        if args.cast and len(r["cast"]) != args.cast:
            continue
        if args.group and args.group.strip("《》").zfill(2) not in (r["id"][:2], r["group"]):
            continue
        text = " ".join([r["id"], r["name"], r["group"], *r["tags"], r["note"], r["use"]])
        if not all(term in text for term in args.keyword):
            continue
        if not (args.group or args.keyword) and not r["id"].endswith("-00"):
            continue
        result.append(r)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("\n".join(map(summary, result)) or "无匹配动作")


def show(r):
    info = dict(r)
    info["viewer"] = asset("动作库.html").as_uri() + "#" + r["id"]
    for key in ("movie", "doc", "front", "glb"):
        if r[key]:
            info[key] = str(asset(r[key]))
    info["tracks"] = {k: str(asset(p)) for k, p in r["tracks"].items()}
    print(json.dumps(info, ensure_ascii=False, indent=2))


def verify_track(name, frames):
    tree, motion = asset(name).read_text(encoding="utf-8").split("MOTION\n", 1)
    width = sum(map(int, re.findall(r"CHANNELS\s+(\d+)", tree)))
    count, step, *rows = motion.splitlines()
    if not width or int(count.split(":")[1]) != frames or len(rows) != frames:
        raise ValueError(f"帧数不符 {name}")
    if not math.isclose(float(step.split(":")[1]), 1/24, abs_tol=1e-8):
        raise ValueError(f"帧率不符 {name}")
    for row in rows:
        values = row.split()
        if len(values) != width or not all(map(math.isfinite, map(float, values))):
            raise ValueError(f"通道异常 {name}")


def verify(data):
    asset("动作库.html")
    track_paths = set()
    groups = set()
    for r in data:
        for key in ("doc", "movie", "front", "glb"):
            if r[key]:
                asset(r[key])
        if r["id"].endswith("-00"):
            groups.add(r["id"])
        for file in r["tracks"].values():
            verify_track(file, r["frames"])
            track_paths.add(file)
    if len({r["id"] for r in data}) != len(data) or len(track_paths) != sum(len(r["cast"]) for r in data):
        raise ValueError("发现重复编号或共用文件")
    if {str(p.relative_to(ROOT).as_posix()) for p in ROOT.rglob("*.bvh")} != track_paths:
        raise ValueError("BVH 清单与索引不一致")
    print(f"{len(groups)} 组连排，{len(data)-len(groups)} 个分段，{len(track_paths)} 个 BVH，24 fps。索引、帧数和通道检查通过。")


def export(r, args):
    out = args.out.expanduser().resolve()
    if out.exists() or out.is_symlink():
        raise ValueError(f"输出目录已存在，换一个新目录以保留原文件 {out}")
    if ROOT == out or ROOT in out.parents:
        raise ValueError("请把输出放在动作资产目录以外")
    if args.preview and not r["id"].endswith("-00") and not shutil.which("ffmpeg"):
        raise ValueError("分段视频需要 FFmpeg。省略 --preview 可直接导出 BVH 和节拍清单。")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".motion-", dir=out.parent) as tmp:
        folder = Path(tmp) / "data"
        folder.mkdir()
        manifest = {k: v for k, v in r.items() if k not in ("doc", "movie", "front", "glb", "tracks")}
        manifest.update(tracks={}, units="cm", up="Y", forward="+Z", local_rotation="ZXY",
                        span_basis="group, 0-based inclusive", beats_basis="clip, 0-based")
        for actor, file in r["tracks"].items():
            verify_track(file, r["frames"])
            dst = folder / (r["id"] + "_" + actor + ".bvh")
            shutil.copyfile(asset(file), dst)
            manifest["tracks"][actor] = dst.name
        if args.preview:
            video = folder / (r["id"] + ".mp4")
            if r["id"].endswith("-00"):
                shutil.copyfile(asset(r["movie"]), video)
            else:
                lo, hi = r["span"]
                subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(asset(r["movie"])),
                                "-vf", f"trim=start_frame={lo}:end_frame={hi+1},setpts=PTS-STARTPTS",
                                "-an", "-r", str(r["fps"]), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
                                "-movflags", "+faststart", str(video)], check=True)
            manifest["preview"] = video.name
        (folder / "motion.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        folder.rename(out)
    print(summary(r))
    print(out / "motion.json")


def main():
    p = argparse.ArgumentParser(description="奇械志动作库 · 查询及导出")
    commands = p.add_subparsers(dest="cmd", required=True)
    ls = commands.add_parser("list", help="列组或检索分段")
    ls.add_argument("keyword", nargs="*", help="名称、标签或说明中的关键词")
    ls.add_argument("--cast", type=int, choices=[1,2,4], help="人数")
    ls.add_argument("--group", help="限定组号或组名并列出分段")
    ls.add_argument("--json", action="store_true")
    commands.add_parser("verify", help="检查索引、文件、帧数和通道")
    for name in ("show","export"):
        sub = commands.add_parser(name, help="查看详情" if name=="show" else "导出全部角色")
        sub.add_argument("key", help="组号、组名、段名或 14-02 形式的分段编号")
        if name=="export":
            sub.add_argument("--out", type=Path, required=True, help="新目录")
            sub.add_argument("--preview", action="store_true", help="附带同帧率 MP4，截取分段需 FFmpeg")
    args = p.parse_args()
    try:
        data = list(catalog())
        if args.cmd == "list":
            find(data, args)
        elif args.cmd == "verify":
            verify(data)
        elif args.cmd == "show":
            show(select(data, args.key))
        else:
            export(select(data, args.key), args)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        sys.exit(f"动作库调用失败 — {exc}")


if __name__ == "__main__":
    main()
