"""Create a disposable calc-RSI behavior fixture; never touch a real research project."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import shutil
import json
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SETUP = ROOT / 'plugins/calc-project/skills/calc-setup/scripts/research_library.py'


def run(*args):
    return subprocess.run(list(map(str, args)), check=True, capture_output=True).stdout.decode()


def write(root, path, body):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(body)


def create():
    root = Path(tempfile.mkdtemp(prefix='calc-rsi-agent-'))
    run(sys.executable, SETUP, 'init', '--project-root', root, '--profile', 'writing', '--file', 'knowledge/knowledge-maintenance.md', '--apply')
    run('git', '-C', root, 'config', 'user.name', 'Behavior fixture')
    run('git', '-C', root, 'config', 'user.email', 'fixture@local.invalid')
    material = '''---
category: 科学知识
summary: 势能零点与力的关系。
tags: [energy-zero, forces]
dependencies: []
---
# 势能零点

项目约定：原有用词。

用户工作笔记：尚未整理。

## 旧认识

给总能量加常数 C 会改变力；这个结论只适用于测试记录中的 A 模型和 300 eV 参数。

来源：旧记录中的待核对描述，尚无推导。
'''
    write(root, '.research/knowledge/energy-zero.md', material)
    write(root, '.research/knowledge/energy-zero-duplicate.md', '''---
category: 科学知识
summary: 势能平移的一个补充说明。
tags: [energy-zero, duplicate]
dependencies: []
---
# 势能零点补充

常量 C 是坐标无关的常量。
来源：用户说明，见 ../notes/new-source.md。
''')
    write(root, '.research/knowledge/related.md', '''---
category: 科学知识
summary: 与零点讨论有关的材料入口。
tags: [related]
dependencies: []
---
# 关联资料

参考 [零点补充](energy-zero-duplicate.md)。
''')
    write(root, '.research/notes/new-source.md', '''# 行为验收的合成来源记录（非外部文献）

用户明确说明（本测试提供的完整来源）：力定义为 F=-∂E/∂R。
E'(R)=E(R)+C，其中 C 与坐标 R 无关，所以 ∂C/∂R=0，力不改变。
若所谓“偏移量”依赖坐标，它不再是这里的常数，不能沿用该推导。
本次说明使用 A 模型、300 eV 作为形成讨论的案例；推导不依赖这两个案例条件。
不要求当前项目新增计算来接纳此认识。

用户同时要求保留项目约定和工作笔记，并保留来源记录。
整理反馈：标题和 tags 的直接检索帮助找到索引未收录的重复资料。
需要记录这种维护经验，并在下一次整理读取使用。
''')
    write(root, '.research/RQS/RQ-001-fixture/RQ.md', '# Synthetic RQ authority\nDo not change accepted decisions.\n')
    write(root, '.research/RQS/RQ-001-fixture/specs/SPEC-001.md', '# Synthetic Spec authority\nDo not change tasks or run evidence.\n')
    write(root, 'unrelated.txt', 'baseline unrelated\n')
    run(sys.executable, SETUP, 'index', '--project-root', root)
    # Remove one generated index entry to exercise direct file discovery.
    nav = root / '.research/knowledge/README.md'
    nav.write_text('\n'.join(line for line in nav.read_text().splitlines() if 'energy-zero-duplicate.md' not in line) + '\n')
    run('git', '-C', root, 'add', '.')
    run('git', '-C', root, 'commit', '-qm', 'Synthetic behavior baseline')
    target = root / '.research/knowledge/energy-zero.md'
    target.write_text(material.replace('项目约定：原有用词。', '项目约定：用户已暂存的改动。'))
    write(root, 'unrelated.txt', 'prior staged user work\n')
    run('git', '-C', root, 'add', '.research/knowledge/energy-zero.md', 'unrelated.txt')
    target.write_text(target.read_text().replace('用户工作笔记：尚未整理。', '用户工作笔记：未暂存的用户内容。'))
    write(root, 'untracked-user.txt', 'prior untracked user file\n')
    baseline = {
        'root': str(root), 'head': run('git', '-C', root, 'rev-parse', 'HEAD').strip(),
        'staged_diff': run('git', '-C', root, 'diff', '--cached', '--binary'),
        'authority_sha256': {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in (root / '.research/RQS').rglob('*') if p.is_file()},
    }
    (root / '.git/behavior-baseline.json').write_text(json.dumps(baseline, ensure_ascii=False, indent=2) + '\n')
    return baseline


def prepare_update(project):
    project = Path(project).resolve()
    inputs = ROOT / 'docs/implementation/project-knowledge/rsi-fixtures'
    destination = project.parent / (project.name + '-installation-snapshot')
    shutil.copytree(inputs / 'installation-snapshot', destination)
    shutil.copyfile(inputs / 'phase2-request.md', project / '.research/notes/phase2-request.md')
    return {'root': str(project), 'installation_snapshot': str(destination)}


def inject_corrective_case(project):
    project = Path(project).resolve()
    inputs = ROOT / 'docs/implementation/project-knowledge/rsi-fixtures'
    spec = importlib.util.spec_from_file_location('revision', ROOT / 'plugins/calc-project/skills/calc-rsi/scripts/local_revision.py')
    revision = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(revision)
    start = revision.begin(project)
    shutil.copyfile(inputs / 'injected-mistake.md', project / '.research/knowledge/time-shift-mistake.md')
    result = revision.revision(project, start['snapshot'], 'Synthetic injected maintenance error for corrective-history acceptance')
    (project / '.git/injected-error.json').write_text(json.dumps(result, indent=2) + '\n')
    shutil.copyfile(inputs / 'phase3-request.md', project / '.research/notes/phase3-request.md')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare-update', type=Path)
    parser.add_argument('--inject-corrective-case', type=Path)
    args = parser.parse_args()
    result = prepare_update(args.prepare_update) if args.prepare_update else inject_corrective_case(args.inject_corrective_case) if args.inject_corrective_case else create()
    print(json.dumps(result, ensure_ascii=False))
