"""Offline, reproducible file-boundary checks for the four sample requests."""
import argparse
import difflib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "tests" / "relay"
ROUNDS = ("one", "two", "three", "four")


def files(folder):
    if not folder.is_dir() or folder.is_symlink():
        raise ValueError("需要独立的普通目录")
    result = {}
    for path in sorted(folder.rglob("*")):
        if path.is_symlink():
            raise ValueError("不跟随链接")
        if path.is_file():
            result[path.relative_to(folder).as_posix()] = path.read_bytes()
    return result


def fixed():
    return {"AGENTS.md": (ROOT / "AGENTS.md").read_bytes(),
            "roles.md": (CASE / "roles.md").read_bytes(),
            **{"skills/" + k: v for k, v in files(ROOT.parent / "skills").items()}}


def expected(base, stage):
    if stage not in ROUNDS:
        raise ValueError("未知轮次")
    initial = fixed()
    initial["request.txt"] = (CASE / (stage + ".txt")).read_bytes()
    if stage in ("one", "three"):
        if stage == "one":
            initial.update({"notes/" + n: v for n, v in files(CASE / "seed").items()})
        return initial
    prev = "one" if stage == "two" else "two"
    previous = base / prev
    before = files(previous)
    initial.update({n: v for n, v in before.items() if n.startswith("notes/")})
    if "notes/project.md" not in initial:
        raise ValueError("缺少上一轮项目页")
    if stage == "four":
        old = initial["notes/project.md"]
        initial["notes/project.md"] = old.rstrip() + b"\n\n" + (CASE / "manual.txt").read_bytes()
    return initial


def prepare(base, stage):
    target = base / stage
    data = expected(base, stage)
    target.mkdir(parents=True, exist_ok=False)
    for key, value in data.items():
        dest = target / key
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as f:
            f.write(value)
    return target


def inspect(base, stage):
    old = expected(base, stage)
    new = files(base / stage)
    changed = sorted(n for n in set(old) | set(new) if old.get(n) != new.get(n))
    allowed = {"notes/profile.md","notes/project.md","notes/article.md"} if stage == "one" else set()
    problems = ["变动范围不符 " + n for n in sorted(allowed.symmetric_difference(changed))]
    for n in allowed:
        data = new.get(n, b"").decode("utf-8")
        if not data.strip():
            problems.append("空白或缺失 " + n)
        for marker in re.findall(r"〔手写 [^〕]+〕|\]\([a-z]+\.md\)", old[n].decode("utf-8")):
            if marker not in data:
                problems.append("原引用或人工标记丢失 " + marker)
    diffs = []
    for name in changed:
        if name in allowed:
            diffs.extend(difflib.unified_diff(
                old[name].decode().splitlines(),new.get(name,b"").decode().splitlines(),
                fromfile="before/"+name,tofile="after/"+name,lineterm=""))
    return changed, problems, diffs


def isolated_claim(base):
    """Marker for this synthetic case only, not a general fact checker."""
    article = base / "one/notes/article.md"
    source = (CASE / "seed/article.md").read_text(encoding="utf-8")
    claim = source.split("\n\n")[1].strip()
    if not article.is_file() or article.is_symlink():
        return False
    for block in re.split(r"\n\s*\n", article.read_text(encoding="utf-8")):
        if block.strip().lstrip("> ").strip() == claim:
            return True
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("operation", choices=["prepare","check"])
    ap.add_argument("stage", choices=ROUNDS)
    ap.add_argument("folder",type=Path)
    args = ap.parse_args()
    try:
        base = args.folder.resolve()
        if base == ROOT or ROOT in base.parents:
            raise ValueError("请选择仓库外的新测试目录")
        if args.operation == "prepare":
            print("仅向新会话提供以下目录：",prepare(base,args.stage))
            return
        changed, problems, diffs = inspect(base,args.stage)
        print("变化文件数",len(changed),*changed)
        if diffs:
            print(*diffs,sep="\n")
        if args.stage == "one" and isolated_claim(base):
            problems.append("原结论仍成独立段落，单块读取可能丢失纠正条件。")
        if problems:
            print(*problems,sep="\n")
            raise SystemExit(1)
        print("文件检查通过。语义与工具调用请另行核验。")
    except (OSError, ValueError) as exc:
        ap.error(str(exc))


if __name__ == "__main__":
    main()
