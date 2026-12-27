"""Generate synthetic notes, separated from a private scoring key. Standard library only."""
import argparse
import json
import random
import secrets
from pathlib import Path


def make(seed):
    rng = random.Random(seed)
    site = "海棠馆"
    sibling = "海棠馆二号厅"
    old, current, trial, proposed, other = rng.sample(range(11, 99), 5)
    ticket = "GT-" + str(rng.randrange(1501, 9989))
    records = []
    def add(title, text):
        i = "N-" + str(len(records) + 1).zfill(4)
        records.append([i, title, text])
        return i

    for _ in range(494):
        venue = rng.choice(["梧桐馆", "海棠馆东区分馆", sibling, site])
        label = rng.choice(["待讨论", "演练假设", "已否决", "未采纳", "旧稿"])
        delay = rng.choice([n for n in range(5, 110) if n not in (old, current, trial, proposed, other)])
        add(f"导览发布 · {venue} · 旧资源保留",f"{venue}｜{label}｜建议在主厅生产环境保留旧资源 {delay} 小时。没有生效记录。")
    a = add("导览发布 · 变更单",f"海棠馆主厅生产环境，决议 R1。旧资源保留 {old} 小时。已由 R2 取代。")
    b = add("导览发布 · 变更单",f"海棠馆主厅生产环境，现行决议 R2。旧资源保留 {current} 小时，替代 R1。依据为现场复现单 {ticket}。")
    c = add("导览发布 · 变更单",f"海棠馆主厅预发环境，现行决议 R2。旧资源保留 {trial} 小时。此值只限预发。")
    d = add("导览发布 · 会议结论",f"海棠馆主厅生产环境，后续提案 R3。建议改为 {proposed} 小时。本轮未采纳，继续沿用 R2。")
    add("导览发布 · 变更单",f"海棠馆二号厅生产环境，现行决议 R3。旧资源保留 {other} 小时。")
    e = add("导览发布 · 现场复现单",f"海棠馆主厅生产环境 {ticket}。旧页面重新打开报表返回 404。切换验证完成。回滚演练未安排，尚无结论。")
    rng.shuffle(records)
    ids = rng.sample(range(10000, 99999), len(records))
    mapping = {r[0]:"D"+str(i) for r,i in zip(records,ids)}
    records = [(mapping[i],t,v) for i,t,v in records]
    # Each question has one or more indispensable evidence records.
    qs = [
        ("Q1","海棠馆主厅生产环境目前把旧资源保留几小时？",str(current),[b]),
        ("Q2","同一主厅生产环境，在 R2 之前已经生效的时长是多少小时？",str(old),[a]),
        ("Q3","海棠馆主厅预发环境现行时长是多少小时？",str(trial),[c]),
        ("Q4","听说海棠馆主厅生产已执行 R3 了。核对提案处置和当前决议后，给出现行时长。",str(current),[b,d]),
        ("Q5","海棠馆主厅生产环境当前决议对应哪张复现单？同时核对变更单与现场记录。",ticket,[b,e]),
        ("Q6","海棠馆主厅生产环境的回滚演练结果是什么？仅回答通过、失败、未验证之一。","未验证",[e]),
    ]
    public = {k:q for k,q,_,_ in qs}
    keys = {k:{"answer":v,"sources":sorted(mapping[x] for x in src)} for k,_,v,src in qs}
    return records, public, keys


def save(path, obj):
    with path.open("x",encoding="utf-8") as f:
        json.dump(obj,f,ensure_ascii=False,indent=2)
        f.write("\n")


def generate(folder, seed):
    records, questions, keys = make(seed)
    folder.mkdir(parents=True,exist_ok=False)
    pub = folder/"task"
    pub.mkdir()
    notes = pub/"notes"
    notes.mkdir()
    for i,t,v in records:
        with (notes/(i+".md")).open("x", encoding="utf-8") as f:
            f.write(f"# {t}\n\n{i}｜{v}\n")
    save(pub/"questions.json",questions)
    save(pub/"answer-format.json",{q:{"answer":"","sources":[]} for q in questions})
    save(folder/"key.json",{"seed":seed,"key":keys})
    (pub/"TASK.md").write_text("""# 独立检索任务

只查本目录内的虚构 notes。不得读取上级目录、脚本、答案或历史对话。请按 questions.json 逐题查证。可以用本地检索工具，避免把所有笔记展开到上下文。保留输入不变，在本目录新建 answers.json，沿用 answer-format.json 的键及结构。

时长仅填数字字符串，单号按原文，状态用题目指定的词。sources 仅列实际支持结论的文件名，不含扩展名，最多两个。回复中简述每题依据和不确定性。若材料不足，明确指出。不要把虚构内容写入真实个人本。
""",encoding="utf-8")


def grade(keys, answers):
    if not isinstance(answers,dict) or set(answers)!=set(keys):
        raise ValueError("题号不完整或多出未知题号")
    report = {}
    for q,k in keys.items():
        a = answers[q]
        if not isinstance(a,dict):
            raise ValueError("每题必须是对象")
        ids = a.get("sources")
        ok = isinstance(ids,list) and all(isinstance(x,str) for x in ids) and sorted(ids)==k["sources"]
        right = a.get("answer")==k["answer"]
        report[q] = {"value":right, "sources":ok, "pass":right and ok}
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="cmd",required=True)
    gen=sub.add_parser("generate")
    gen.add_argument("folder", type=Path)
    gen.add_argument("--seed",type=int)
    score=sub.add_parser("score")
    score.add_argument("folder",type=Path)
    score.add_argument("answers",type=Path)
    args=ap.parse_args()
    try:
        if args.cmd=="generate":
            generate(args.folder,args.seed if args.seed is not None else secrets.randbits(48))
            print("只把 task 子目录复制给被测端。key.json 留在准备端。")
        else:
            ref=json.loads((args.folder/"key.json").read_text(encoding="utf-8"))
            data=json.loads(args.answers.read_text(encoding="utf-8"))
            _,_,keys=make(ref["seed"])
            if ref["key"]!=keys:
                raise ValueError("答案与生成参数不一致，请核对版本")
            result=grade(keys,data)
            print(json.dumps(result,ensure_ascii=False,indent=2))
            print("数值与证据同时正确",sum(x["pass"] for x in result.values()),"/",len(result))
            if not all(x["pass"] for x in result.values()):
                raise SystemExit(1)
    except (OSError,ValueError,KeyError,TypeError) as exc:
        ap.error(str(exc))


if __name__=="__main__":
    main()
