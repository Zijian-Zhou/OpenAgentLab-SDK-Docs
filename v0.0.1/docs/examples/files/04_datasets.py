"""04 Datasets: list / get / items, create with a sample file, append / replace samples, update, manifest import, delete.
04 数据集：list / get / items、带样本文件新建、追加 / 替换样本、修改、清单导入、删除。

Sample files: JSONL / JSON / CSV / TSV / Parquet / ZIP, as a path or (filename, bytes).
样本文件支持 JSONL / JSON / CSV / TSV / Parquet / ZIP，可传路径或 (文件名, bytes)。
Scopes: datasets:read; --apply needs datasets:write (experiment manager).
需要的 scope：datasets:read；--apply 需要 datasets:write（实验管理员）。
--apply: creates sdk-example-dataset (3 samples, temp file), appends, replaces, updates, then deletes it.
--apply：新建 sdk-example-dataset（3 条样本，临时文件），追加、替换、修改后删除。
  --manifest ID also re-imports an existing manifest dataset (queues its re-import; use with care).
  --manifest ID 另外对平台上一个已有的清单数据集重新导入（会排队重新导入该数据集，慎用）。
"""

import json
import os
import tempfile

from _common import PREFIX, connect, names, parser, show, skipped

SAMPLES = [{"question": "What is 2 + 3?", "answer": "5"},
           {"question": "What is 17 * 23?", "answer": "391"},
           {"question": "What is 100 / 4?", "answer": "25"}]


def main():
    ap = parser(__doc__)
    ap.add_argument("--manifest", help="(--apply) re-import this manifest dataset (numeric id) / 重新导入该清单数据集（数字 id）")
    args = ap.parse_args()
    lab = connect()

    datasets = lab.datasets.list()
    print("Datasets / 数据集:", names(datasets))
    if datasets:
        first = datasets[0]
        show("datasets.get", lab.datasets.get(first["id"]))
        items = lab.datasets.items(first["id"], split="test")
        print(f"items({first['name']}, split='test'): {len(items)} samples / 条")
        if items:
            show("first sample / 第一条", items[0])

    if not args.apply:
        skipped("create / upload / update / import / delete datasets / 新建、上传、修改、导入、删除数据集")
        return
    ds = None
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "sdk_example.jsonl")
        with open(path, "w", encoding="utf-8") as handle:
            handle.writelines(json.dumps(row) + "\n" for row in SAMPLES)
        try:
            ds = lab.datasets.create(f"{PREFIX}dataset", path, input_field="question", answer_field="answer",
                                     split="test", task_type="qa", description="open-agentlab 示例，可删除")
            show("datasets.create", ds)
            more = json.dumps({"question": "What is 9 - 4?", "answer": "5"}).encode() + b"\n"
            show("upload(mode=append)", lab.datasets.upload(ds["id"], ("more.jsonl", more), mode="append",
                                                            input_field="question", answer_field="answer"))
            show("upload(mode=replace)", lab.datasets.upload(ds["id"], path, mode="replace",
                                                             input_field="question", answer_field="answer"))
            print("items:", [item.get("input") for item in lab.datasets.items(ds["id"])])
            show("datasets.update", lab.datasets.update(ds["id"], description="已修改", version="1"))
            if args.manifest:
                show("import_manifest", lab.datasets.import_manifest(args.manifest))
        finally:
            if ds:
                lab.datasets.delete(ds["id"])
                print("Deleted / 已删除", ds.get("name"))


if __name__ == "__main__":
    main()
