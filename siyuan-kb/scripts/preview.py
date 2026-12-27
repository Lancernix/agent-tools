"""Read-only initialization planner. No network or live writes."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOP = ["00 Home","01 Personal","02 Projects","03 Knowledge","04 Reading","05 Inbox","99 System"]
NAMES = set("profile focus map domain topic article essay project reading".split())


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def catalog():
    base = ROOT / "bootstrap"
    m = read_json(base / "manifest.json")
    require(m["schema"] == 1 and m["notebook"] == "Personal", "清单版本或范围错误")
    paths, parents, edges = {}, {}, {}
    roots = []
    for o in m["pages"]:
        k, name, p = o["key"], o["title"], o["parent"]
        require(re.fullmatch("[a-z0-9-]+", k) and k not in paths, "无效或重复键")
        require(name.strip() == name and name and "/" not in name, "无效标题")
        require(p is None or p in paths, "父页面必须排在子页面之前")
        if p is None:
            roots.append(name)
        path = name if p is None else paths[p]+"/"+name
        require(path not in paths.values(), "同级重名")
        paths[k], parents[k] = path, p
        require(o["file"] == "pages/"+k+".md","非法来源")
        src = base / o["file"]
        require(src.resolve().parent == base / "pages", "文件超出导入范围")
        s = src.read_text(encoding="utf-8")
        require(s.startswith("# "+name+"\n\n"), "标题不匹配 "+k)
        require("虚构示例" not in s and "CANARY" not in s, "样例混入")
        links = re.findall(r"\]\(([^)]+)\)", s)
        require(all(re.fullmatch(r"[a-z0-9-]+\.md", x) for x in links), "需审核外部引用")
        edges[k] = [x[:-3] for x in links]
    require(roots == TOP, "入口不符")
    require({k for k in parents if parents[k]=="templates"} == {"tpl-"+n for n in NAMES}, "模板不齐")
    require(all(t in paths for arr in edges.values() for t in arr), "断链")
    seen, todo = set(), ["home"]
    while todo:
        k = todo.pop()
        if k not in seen:
            seen.add(k)
            todo.extend(edges[k])
    require(seen == set(paths), "存在从首页无法抵达的页面")
    return paths, parents, edges


def preview(inventory=None):
    paths, parents, edges = catalog()
    existing, used = {}, set()
    if inventory is not None:
        require(inventory["notebook"] == "Personal" and isinstance(inventory["documents"],list),"仅接受个人本清单")
        for doc in inventory["documents"]:
            i, path = doc["id"],doc["path"]
            require(isinstance(i,str) and i.strip() and i not in used,"标识重复或为空")
            require(isinstance(path,str) and all(x.strip() and x not in (".","..") for x in path.split("/")), "无效路径")
            used.add(i)
            existing[path] = existing.get(path,0)+1
    status = {}
    for k,path in paths.items():
        p = parents[k]
        count = existing.get(path,0)
        if inventory is None:
            status[k] = "PLAN"
        elif count>1 or (p and status[p]=="BLOCK") or (not count and any(x.startswith(path+"/") for x in existing)):
            status[k] = "BLOCK"
        else:
            status[k] = "KEEP" if count else "MISSING"
    return [dict(key=k,path=v,status=status[k],links=edges[k]) for k,v in paths.items()]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory",type=Path,help="离线目录清单，不含正文")
    parser.add_argument("--json",action="store_true")
    args = parser.parse_args()
    try:
        result = preview(read_json(args.inventory) if args.inventory else None)
        if args.json:
            print(json.dumps(result,ensure_ascii=False,indent=2))
        else:
            for r in result:
                print(f"{r['status']:8} {r['path']}")
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.error(str(exc))
