# Zotero 文献范围

使用用户指定的分类及其全部子分类。分类有歧义时先确认。

先运行 `doctor --json`。调用 `collections --json` 得到分类 key 与 `parentCollection`，从用户确认的根 key 递归计算后代 key；对每个 key 调用：

```bash
python3 <plugin-root>/skills/get-zotero/scripts/zotero.py inventory \
  --collection-key <collection-key> --json
```

合并并按父条目 key 去重后，若当前阶段只筛查题录和摘要，为每条目调用：

```bash
python3 <plugin-root>/skills/get-zotero/scripts/zotero.py content \
  <item-key> --mode metadata-only
```

该模式只返回条目元数据与摘要，不枚举附件，也不取索引全文。只有进入需要阅读全文的阶段，才调用：

```bash
python3 <plugin-root>/skills/get-zotero/scripts/zotero.py content \
  <item-key> --mode auto --out-dir <temporary-directory>
```

验证 stdout manifest 的 `schema_version == 1`、`item_key` 与请求一致、`content.kind` 有效且文件 artifact 存在后才读取。`text-file` 可作为正文证据；`pdf-file` 在任何需要支撑具体结果、数值、方法比较或局限性的全文主张时定向解析，图、表、公式或页内位置同样如此；`metadata-only` 只能用于题录和原始摘要；`error` 按 `code` 与 `next_step` 处理且不写成无全文。不得直接调用 Zotero HTTP API、导入 `get-zotero` Python 模块或访问 Zotero 配置/附件路径。

全文取证时逐项检查所选文献的直接附件清单，区分正文与补充材料；涉及图、表或缺页时核对原附件，记录无法读取的材料及其对结论的影响。
