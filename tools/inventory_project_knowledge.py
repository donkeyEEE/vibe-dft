"""Read-only source inventory; preserve the original source baseline."""
from pathlib import Path
import subprocess, csv, re, collections, posixpath, hashlib, argparse
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--output", type=Path, default=Path("docs/implementation/project-knowledge/current"))
args=parser.parse_args()
out=(root/args.output).resolve()
if out == (root/"docs/implementation/project-knowledge").resolve():
    parser.error("original source baseline must not be overwritten; use a separate output directory")
out.mkdir(parents=True, exist_ok=True)
paths=[Path(x) for x in subprocess.check_output(['rg','--files','--hidden','plugins'],cwd=root,text=True).splitlines() if not any(v in Path(x).parts for v in ('__pycache__','.pytest_cache','.git'))]
pathset={p.as_posix() for p in paths}
edges=[]
for p in paths:
    if p.suffix not in {'.md','.yaml','.yml','.py','.json','.sh','.template','.toml'}: continue
    if (root/p).stat().st_size>1500000: continue
    for n,line in enumerate((root/p).read_text(errors='replace').splitlines(),1):
        # Resolve explicit Markdown links relative to their containing document.
        for raw in re.findall(r'\]\(([^)]+)\)',line):
            raw=raw.split('#')[0].strip('<>')
            if not raw or '://' in raw: continue
            target=posixpath.normpath(posixpath.join(p.parent.as_posix(),raw))
            if target in pathset: edges.append((p.as_posix(),n,target,'resolved-markdown-link'))
        # Quoted local paths in manifests/docs. Conservative: only existing files.
        for raw in re.findall(r'(?:["`\s]|^)((?:\.\./)*(?:references|assets|scripts|static|workflows|templates|resources)/[^\s`"\x27,;)]+)',line):
            raw=raw.rstrip('.:')
            target=posixpath.normpath(posixpath.join(p.parent.as_posix(),raw))
            if target in pathset: edges.append((p.as_posix(),n,target,'existing-relative-path'))
        # Repository/skill-relative paths in code and release tests (text evidence).
        for raw in re.findall(r'["\x27`]((?:plugins|skills)/[^"\x27`\s]+)["\x27`]',line):
            target=raw if raw.startswith('plugins/') else (Path('plugins')/p.parts[1]/raw).as_posix()
            if target in pathset: edges.append((p.as_posix(),n,target,'existing-literal-path'))
edges=sorted(set(edges))
with (out/'consumer-edges.tsv').open('w') as f:
    w=csv.writer(f,delimiter='\t', lineterminator='\n');w.writerow(['consumer','line','target','evidence']);w.writerows(edges)
with (out/'paths.tsv').open('w') as f:
    w=csv.writer(f,delimiter='\t', lineterminator='\n');w.writerow(['path','bytes','skill_or_plugin_owner','area','sha256','mode'])
    for p in sorted(paths):
        parts=p.parts;owner='/'.join(parts[:4]) if len(parts)>3 and parts[2]=='skills' else '/'.join(parts[:2]); area=parts[4] if owner.count('/')==3 and len(parts)>4 else (parts[2] if len(parts)>2 else '')
        w.writerow([p.as_posix(),(root/p).stat().st_size,owner,area,hashlib.sha256((root/p).read_bytes()).hexdigest(),oct((root/p).stat().st_mode & 0o777)])
lines=['# 四插件资源目录快照','','生成命令：`python tools/inventory_project_knowledge.py`。仅读取 plugins；不读取 reference。', '', '文件数包含插件源码、测试、构建资料与资源，不等于发布包文件数。消费者边是静态证据，不是运行轨迹；未命中不表示无消费者。路径字面量不等于实际读取。', '', '| Skill | 文件数 | 所属一级目录及文件数 |', '|---|---:|---|']
for skill in sorted((root/'plugins').glob('*/skills/*/SKILL.md')):
    rel=skill.parent.relative_to(root); own=[p for p in paths if p.is_relative_to(rel)]
    counts=collections.Counter(p.relative_to(rel).parts[0] if len(p.relative_to(rel).parts)>1 else '(入口文件)' for p in own)
    lines.append(f'| `{rel}` | {len(own)} | '+', '.join(f'{k}: {v}' for k,v in sorted(counts.items()))+' |')
lines+=['','## 插件共享与发布层','']
for plugin in sorted((root/'plugins').iterdir()):
    if not plugin.is_dir():continue
    own=[p for p in paths if p.parts[1]==plugin.name and (len(p.parts)<3 or p.parts[2]!='skills')]
    lines.append(f'- `{plugin.relative_to(root)}`：skill 目录之外 {len(own)} 个文件；精确路径见 paths.tsv。')
(out/'directory-summary.md').write_text('\n'.join(lines)+'\n')
print(f'{len(paths)} paths; {len(edges)} static evidence edges; {(out/"directory-summary.md")}')
