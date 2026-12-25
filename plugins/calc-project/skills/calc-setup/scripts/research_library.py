#!/usr/bin/env python3
"""Setup-owned project library CLI. All project paths are explicit, never install-relative."""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from urllib.parse import quote

try:
    import yaml
except ImportError:
    yaml = None

SEED = Path(__file__).resolve().parents[1] / 'assets/initial-library'
AREAS = ('knowledge', 'writing-materials')
TEXT_SUFFIXES = {'.md', '.txt', '.py', '.sh', '.template', '.tex', '.R', '.r', '.svg', '.yaml', '.yml'}


def within(root: Path, relative: str) -> Path:
    target = root / relative
    if Path(relative).is_absolute() or not target.resolve().is_relative_to(root.resolve()):
        raise ValueError(f'path escapes selected root: {relative}')
    for path in [target, *target.parents]:
        if path == root.parent:
            break
        if path.is_symlink():
            raise ValueError(f'symlink is outside the write contract: {relative}')
    return target.resolve()


def metadata(path: Path) -> dict:
    """Read only the opening metadata, bounded to 64 KiB, never the document body."""
    if yaml is None:
        raise ValueError('PyYAML is required for the metadata interface')
    if path.suffix not in TEXT_SUFFIXES or path.name == 'README.md':
        return {}
    header = []
    size = 0
    with path.open(encoding='utf-8-sig') as stream:
        first = stream.readline(4096)
        size += len(first.encode())
        if first.rstrip() == '---':
            for line in stream:
                size += len(line.encode())
                if size > 65536:
                    raise ValueError(f'metadata exceeds 64 KiB: {path.name}')
                if line.rstrip() == '---':
                    break
                header.append(line)
            else:
                raise ValueError(f'unclosed metadata: {path.name}')
        else:
            line = first
            while line:
                stripped = line.lstrip()
                if stripped.startswith(('#!', '# -*-')):
                    pass
                elif stripped.startswith(('#', '%')):
                    value = stripped[1:]
                    if value.startswith(' '):
                        value = value[1:]
                    if not value.strip() and header:
                        break
                    if value.startswith('Source:'):
                        break
                    header.append(value)
                else:
                    break
                line = stream.readline(4096)
                size += len(line.encode())
                if size > 65536:
                    raise ValueError(f'metadata exceeds 64 KiB: {path.name}')
    result = yaml.safe_load(''.join(header)) if header else {}
    if not isinstance(result, dict):
        return {}
    if not all(isinstance(result.get(key), str) and result[key].strip() for key in ('category', 'summary')):
        return {}
    if not isinstance(result.get('tags'), list) or not all(isinstance(tag, str) for tag in result['tags']):
        return {}
    dependencies = result.get('dependencies', [])
    if not isinstance(dependencies, list) or not all(isinstance(dep, str) for dep in dependencies):
        raise ValueError(f'dependencies must be a list of relative file names: {path.name}')
    if result.get('asset') and not isinstance(result['asset'], str):
        raise ValueError(f'asset must be a relative file name: {path.name}')
    return result


def catalog(root: Path) -> tuple[dict, list]:
    if yaml is None:
        raise ValueError('PyYAML is required for the metadata interface')
    items, warnings = {}, []
    for area in AREAS:
        directory = within(root, area)
        if not directory.exists():
            continue
        for path in sorted(directory.iterdir()):
            if path.name == 'README.md' or not path.is_file():
                continue
            relative = path.relative_to(root).as_posix()
            try:
                within(root, relative)
                meta = metadata(path)
                if meta:
                    items[relative] = meta
                elif path.suffix in TEXT_SUFFIXES:
                    warnings.append({'path': relative, 'reason': 'missing metadata; direct file search remains available'})
            except (ValueError, UnicodeError, yaml.YAMLError if yaml else ValueError) as error:
                warnings.append({'path': relative, 'reason': str(error)})
    return items, warnings


def replace_atomic(path: Path, data: bytes):
    if path.is_file() and path.read_bytes() == data:
        return
    mode = path.stat().st_mode & 0o777 if path.exists() else 0o644
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix='.' + path.name + '.', dir=path.parent)
    try:
        with os.fdopen(descriptor, 'wb') as stream:
            stream.write(data)
        Path(temporary).chmod(mode)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)



def create_new(path: Path, data: bytes, mode: int):
    """Publish a complete file exclusively; interruption never leaves a partial target."""
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix='.' + path.name + '.', dir=path.parent)
    try:
        with os.fdopen(descriptor, 'wb') as stream:
            stream.write(data)
        Path(temporary).chmod(mode)
        os.link(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def rebuild_indexes(root: Path, apply: bool = True) -> dict:
    items, warnings = catalog(root)
    outputs = {}
    for area in AREAS:
        groups = defaultdict(list)
        for relative, meta in items.items():
            if Path(relative).parts[0] == area:
                groups[meta['category']].append((Path(relative).name, meta['tags']))
        lines = ['# ' + ('知识资料' if area == 'knowledge' else '写作方法和素材'), '', '由实际文件元数据重建；未命中时直接搜索文件。', '']
        for category, entries in sorted(groups.items()):
            lines.extend(['## ' + ' '.join(category.split()), ''])
            for name, tags in sorted(entries):
                label = name.replace('\\', '\\\\').replace('[', '\\[').replace(']', '\\]')
                lines.append(f'- [{label}]({quote(name)}) — ' + '、'.join(' '.join(tag.split()) for tag in tags))
            lines.append('')
        relative = area + '/README.md'
        outputs[relative] = '\n'.join(lines)
        if apply:
            replace_atomic(within(root, relative), outputs[relative].encode())
    return {'indexes': sorted(outputs), 'materials': len(items), 'warnings': warnings, 'preview': outputs if not apply else None}


def selection(seed: Path, profile: str, tags: list, files: list, everything: bool) -> list[str]:
    items, warnings = catalog(seed)
    if warnings:
        raise ValueError(f'initial library metadata errors: {warnings}')
    chosen = set(files)
    for name, meta in items.items():
        searchable = ' '.join([name, *meta['tags']]).casefold()
        if everything or (tags and any(tag.casefold() in searchable for tag in tags)):
            chosen.add(name)
        elif not tags and not files:
            if profile == 'compute' and name.startswith('knowledge/'):
                chosen.add(name)
            elif profile == 'writing' and name.startswith('writing-materials/'):
                chosen.add(name)
    if not chosen:
        raise ValueError('no materials selected; use --file, --tag or --all')
    asset_owners = {}
    for name, meta in items.items():
        if meta.get('asset'):
            asset_owners[within(seed, str(Path(name).parent / meta['asset'])).relative_to(seed).as_posix()] = name
    pending = list(chosen)
    while pending:
        name = pending.pop()
        path = within(seed, name)
        if not path.is_file():
            raise ValueError(f'selected material or dependency missing: {name}')
        dependencies = list(items.get(name, {}).get('dependencies', []))
        if items.get(name, {}).get('asset'):
            dependencies.append(items[name]['asset'])
        for dependency in dependencies:
            relative = within(seed, str(Path(name).parent / dependency)).relative_to(seed).as_posix()
            if relative not in chosen:
                chosen.add(relative)
                pending.append(relative)
        if name in asset_owners and asset_owners[name] not in chosen:
            chosen.add(asset_owners[name])
            pending.append(asset_owners[name])
    return sorted(chosen)


def supplement(project: Path, seed: Path, profile='supplement', tags=(), files=(), everything=False, apply=False) -> dict:
    seed = seed.resolve()
    library = within(project, '.research')
    selected = selection(seed, profile, list(tags), list(files), everything)
    source_info = json.loads((seed / 'provenance.json').read_text())
    if not isinstance(source_info, dict) or source_info.get('schema_version') != 1 or not all(isinstance(source_info.get(key), str) for key in ('package', 'package_version')) or not isinstance(source_info.get('sources'), dict):
        raise ValueError('invalid initial library provenance')
    if any('AI-Computational-Chemist' in source_info['sources'].get(name, {}).get('source', '') for name in selected):
        selected = sorted(set(selected) | {'LICENSE-AICC.txt'})
    origin_path = within(library, 'initial-library-sources.json')
    origins = json.loads(origin_path.read_text()) if origin_path.exists() else {'schema_version': 1, 'sources': {}}
    if not isinstance(origins, dict) or origins.get('schema_version') != 1 or not isinstance(origins.get('sources'), dict):
        raise ValueError('invalid existing initial-library-sources.json; preserve it and reconcile before retry')
    actions, prepared = [], []
    # Inspect every target before applying any action.
    for name in selected:
        source, target = within(seed, name), within(library, name)
        data = source.read_bytes()
        if target.exists():
            status = 'present' if target.is_file() and target.read_bytes() == data else 'conflict'
        else:
            status = 'add'
        actions.append({'path': '.research/' + name, 'status': status})
        prepared.append((name, source, target, data))
    indexes, errors = None, []
    if apply:
        for action, (name, source, target, data) in zip(actions, prepared):
            if action['status'] == 'add':
                try:
                    create_new(target, data, source.stat().st_mode & 0o777)
                    action['status'] = 'added'
                except OSError as error:
                    action.update(status='failed', reason=str(error))
            if action['status'] in {'added', 'present'}:
                origins['sources'].setdefault(name, {'package': source_info['package'], 'package_version': source_info['package_version'], 'seed_sha256': hashlib.sha256(data).hexdigest(), 'origin': source_info['sources'].get(name, {})})
        try:
            replace_atomic(origin_path, (json.dumps(origins, ensure_ascii=False, indent=2, sort_keys=True) + '\n').encode())
            indexes = rebuild_indexes(library)
        except (OSError, ValueError) as error:
            errors.append(str(error))
    return {'schema_version': 1, 'ok': not errors and not any(a['status'] in {'conflict', 'failed'} for a in actions), 'actions': actions, 'indexes': indexes, 'errors': errors}



def project_documents(profile: str, cluster: bool) -> dict[str, str]:
    ignore = '# calc-project:research:start\n/.calc-project/\n/原始数据/\n__pycache__/\n.pytest_cache/\n*.pyc\n*.h5\n*.hdf5\nWAVECAR\nCHGCAR\nCHG\nvasprun.xml\n# calc-project:research:end\n'
    if profile == 'supplement':
        return {'.gitignore': ignore}
    configuration = '## Calculation Configuration\n\nTracker adapter: local-markdown\nRQ location: .research/RQS/<rq-id>-<slug>/\n'
    if profile == 'compute':
        configuration += 'Data root: 原始数据/\n'
    if cluster:
        configuration += 'Software profile: .research/software-profiles.md\n'
    architecture = '''## Research Structure

- `.research/RQS/`：项目统一编号的 RQ，包含 RQ.md、按需创建的 RQ-CONTEXT.md、已发布 Specs 及派生进度记录。
- `.research/ISSUES/`：项目统一编号的待探究问题及其调查记录。
- `.research/knowledge/`：可迭代的科学知识、工具知识、案例、计算模板和脚本，资料平铺。
- `.research/knowledge-evaluations/`：calc-rsi 按用户选择执行的候选包 A/B 评测记录；不作为研究知识或日常检索资料，测试快照排除此目录。
- `.research/writing-materials/`：domain-research 写作指南及项目自行积累的补充材料，资料平铺。各写作 skill 的方法、模板和图件素材由所属 skill 保存。
- `.research/notes/`：自由格式临时研究笔记。
- `.research/outputs/`：实际文献笔记、分析、图表、报告、论文和回复信等研究成果。
- `.research/software-profiles.md`：请求集群配置时创建的软件/环境配置入口。
- `原始数据/`：需要计算时创建的数据根，内部组织由计算任务确定；大型计算输出不进入 Git。

研究问题、接受的科学方案和历史 Run 输入仍分别由 RQ、Spec、Run 权威记录负责；目录导航和进度摘要不改变其权威。
'''
    progress = '''## Progress Record Contract

每个 RQ 在 RQ.md 同级维护 tracker.json，仅作为该 RQ 全部已发布 Spec 的派生摘要。
RQ.md 与 Spec 是权威；空项目不创建记录。顶层包含 schema_version: 1、含时区 updated_at 和单个 rq 对象。
rq 包含 id、title、status、source、specs；Spec 包含 id、title、status、source、tasks；
Task 包含 id、title、status、runs；Run 包含 id、status、布尔 current。source 为项目相对路径，空集合为 []。
ID 通过 RQ source 与完整父链定位；状态照录权威记录，不由子状态推断，不复制科学正文。
先更新权威记录，立即同步受影响 RQ 的 tracker 并核对一致性，再继续执行或交接；跨 RQ 移动同步双方。
写入前重读并合并其他写入者的变更。失败时报告未同步范围，恢复后优先修复。
创建时向根 .gitignore 追加该 tracker 的精确项目相对忽略路径，保留其他规则。
缺失、损坏或需核对时，从该 RQ.md 和全部已发布 Spec 重建；不可完整读取时报告缺口。
总览按 RQ location 枚举实际 RQ，不能遗漏缺少 tracker 的 RQ，不保存项目级记录。
'''
    documents = {
        '.gitignore': ignore,
        'AGENTS.md': '开展研究工作前读取 [项目上下文](CONTEXT.md)、[目录与配置](ARCHITECTURE.md)及[研究资料使用协议](.research/README.md)。\n研究、设计、执行、排障、解释或写作需要科学或工具知识时，先从[知识资料索引](.research/knowledge/README.md)定位并阅读相关卡片正文；资料不足或需要核对时效性时再定向查证。\n定位研究问题或执行前读取选定 RQ、已有 RQ-CONTEXT、Spec 和其引用的 Run 证据。\n权威记录变化后立即同步所属 RQ 的 tracker 并核对，再继续执行或交接；见 [进度记录契约](ARCHITECTURE.md#progress-record-contract)。\n',
        'CONTEXT.md': '记录本项目已经确认的领域术语、含义与共用概念；项目特定定义与 RQ 特定含义分别维护。\n',
        'ARCHITECTURE.md': architecture + '\n' + configuration + '\n' + progress,
        '.research/README.md': '''# 研究文档入口

目录职责、数据边界和配置见 [ARCHITECTURE.md](../ARCHITECTURE.md#research-structure)。

- [知识资料](knowledge/README.md)
- [写作方法和素材](writing-materials/README.md)

用户选择执行的知识候选 A/B 记录保存在 `knowledge-evaluations/`，由 calc-rsi 审计使用；日常资料检索从上述索引进入。

需要研究、设计、执行、排障、解释或写作参考时，先用分类、文件名和 tags 选择候选，必要时读 summary，再读相关正文及必要来源。索引未命中或过时，直接搜索实际文件元数据和正文；缺资料时可依据已有证据或定向查证继续，不自动初始化。

采用资料时引用项目相对路径及必要原始来源。项目资料内链接相对当前文件解析；资料与 Spec 冲突时说明冲突，以 Spec 为准。可复用认识可提炼并保留来源，实际成果与调查历史保持各自职责，不改写历史 Run 证据。
''',
    }
    if cluster:
        documents['.research/software-profiles.md'] = '# 集群与软件配置\n\n<!-- cluster-profile-status:start -->\nVerification: unavailable — 尚未提供集群目标及软件配置值，未执行探测。填写具体配置后由 calc-setup 的环境验证器记录实际证据。\n<!-- cluster-profile-status:end -->\n'
    return documents


def initialize(project: Path, seed: Path, profile='compute', tags=(), files=(), everything=False, cluster=False, apply=False) -> dict:
    if profile == 'supplement' and cluster:
        raise ValueError('cluster configuration requires a full project profile')
    legacy = list(project.glob('*/01-rqs')) if project.exists() else []
    if profile != 'supplement' and (legacy or (project / '02原始数据').exists()):
        raise ValueError('legacy project layout requires an explicitly approved migration, not initialization')
    # Validate material selection and every existing target before scaffolding.
    resources = supplement(project, seed, profile, tags, files, everything, apply=False)
    git_probe = subprocess.run(['git', '-C', str(project), 'rev-parse', '--show-toplevel'], capture_output=True, text=True)
    git_ready = git_probe.returncode == 0
    if git_ready and Path(git_probe.stdout.strip()).resolve() != project.resolve():
        raise ValueError('selected project is inside another Git repository; resolve the project root before initialization')
    plans = []
    for relative, body in project_documents(profile, cluster).items():
        marker = '# calc-project:research:' if relative == '.gitignore' else '<!-- calc-project:research:'
        block = body if relative == '.gitignore' else marker + 'start -->\n' + body + marker + 'end -->\n'
        path = within(project, relative)
        if path.exists() and not path.is_file():
            plans.append((relative, 'conflict', None))
            continue
        current = path.read_bytes().decode('utf-8') if path.exists() else ''
        if relative == '.research/software-profiles.md' and path.is_file():
            plans.append((relative, 'present', current))
            continue
        if relative == 'ARCHITECTURE.md' and '## Calculation Configuration' in current and marker + 'start' not in current:
            plans.append((relative, 'conflict', None))
            continue
        if block in current:
            status, desired = 'present', current
        elif marker + 'start' in current:
            status, desired = 'conflict', None
        else:
            status = 'append' if path.exists() else 'add'
            desired = current + ('\n' if current.endswith('\n') else '\n\n') + block if current else block
        if profile == 'compute' and desired is not None and relative in ('AGENTS.md', '.gitignore'):
            addition = ('由智能体按任务需要通过 calc-ao 选择要更新的文档，允许文档与图谱暂时不一致。'
                        '跨项目更新用当前项目作集中库，按 AO Projects 表中的名称指定来源。删除单列，仅在用户要求时完整重建。'
                        if relative == 'AGENTS.md' else '/.research/ao/research.db*')
            if addition not in desired:
                if relative == 'AGENTS.md':
                    end = marker + 'end -->\n'
                    desired = desired.replace(end, end + '\n' + addition + '\n', 1)
                else:
                    desired += '\n' + addition + '\n'
                if status == 'present':
                    status = 'append'
        plans.append((relative, status, desired))
    directories = ['.research/' + name for name in (*AREAS, 'knowledge-evaluations', 'RQS', 'ISSUES', 'notes', 'outputs')] if profile != 'supplement' else ['.research/' + name for name in AREAS]
    if profile == 'compute':
        directories.append('原始数据')
    for relative in directories:
        path = within(project, relative)
        if path.exists() and not path.is_dir():
            raise ValueError(f'directory target occupied: {relative}')
    actions = [{'path': name, 'status': status} for name, status, _ in plans]
    result = {'schema_version': 1, 'ok': resources['ok'] and not any(status == 'conflict' for _, status, _ in plans), 'documents': actions, 'directories': directories, 'git': 'present' if git_ready else 'initialize', 'resources': resources}
    if not apply or any(status == 'conflict' for _, status, _ in plans):
        return result
    project.mkdir(parents=True, exist_ok=True)
    if not git_ready:
        subprocess.run(['git', 'init', str(project)], check=True, capture_output=True, text=True)
    for relative in directories:
        within(project, relative).mkdir(parents=True, exist_ok=True)
    for action, (relative, status, desired) in zip(actions, plans):
        if status in {'add', 'append'}:
            replace_atomic(within(project, relative), desired.encode())
            action['status'] = 'added' if status == 'add' else 'appended'
    result['resources'] = supplement(project, seed, profile, tags, files, everything, apply=True)
    result['ok'] = result['resources']['ok']
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest='command', required=True)
    listing = subparsers.add_parser('catalog')
    listing.add_argument('--seed', type=Path, default=SEED)
    index = subparsers.add_parser('index')
    index.add_argument('--project-root', type=Path, required=True)
    index.add_argument('--dry-run', action='store_true')
    initialize_parser = subparsers.add_parser('init', aliases=['supplement'])
    initialize_parser.add_argument('--project-root', type=Path, required=True)
    initialize_parser.add_argument('--seed', type=Path, default=SEED)
    initialize_parser.add_argument('--profile', choices=['compute', 'writing', 'supplement'], default=None)
    initialize_parser.add_argument('--tag', action='append', default=[])
    initialize_parser.add_argument('--file', action='append', default=[])
    initialize_parser.add_argument('--all', action='store_true')
    initialize_parser.add_argument('--apply', action='store_true')
    initialize_parser.add_argument('--cluster', action='store_true')
    args = parser.parse_args()
    try:
        if args.command == 'catalog':
            items, warnings = catalog(args.seed.resolve())
            result = {'schema_version': 1, 'items': items, 'warnings': warnings}
        elif args.command == 'index':
            result = {'schema_version': 1, **rebuild_indexes(args.project_root.resolve() / '.research', apply=not args.dry_run)}
        else:
            if args.command == 'init':
                result = initialize(args.project_root.resolve(), args.seed, args.profile or 'compute', args.tag, args.file, args.all, args.cluster, args.apply)
            else:
                if args.cluster:
                    raise ValueError('--cluster requires init with a full project profile')
                result = supplement(args.project_root.resolve(), args.seed, args.profile or 'supplement', args.tag, args.file, args.all, args.apply)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0 if result.get('ok', True) else 2
    except (OSError, ValueError, RuntimeError) as error:
        print(json.dumps({'schema_version': 1, 'ok': False, 'error': str(error)}, ensure_ascii=False))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
