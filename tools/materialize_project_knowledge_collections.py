"""Bundle native multi-file materials without breaking their relative paths.

Flat project libraries store a normal ZIP plus one metadata/reading guide.
ZIP members retain native source bytes, names and permissions; future task use
expands a chosen project version into its working directory. No exporter code
or shared icon/schema library is moved into these material collections.
"""
from __future__ import annotations

from collections import defaultdict
import ast
import hashlib
import io
import json
import sys
from pathlib import Path
import zipfile


from materialize_project_knowledge_seed import (
    DEST, EVIDENCE, LOCAL_REV, ROOT, checked_source, metadata, read_rows, write,
)
from plan_project_knowledge_transfer import native_collection

FIGURE_SUMMARIES = {
    'figure_ImmunoStruct': ('比较柱状图与消融柱状图的版式、标注素材', ['柱状图', '消融', 'comparison']),
    'figure_CellSpliceNet': ('紧凑比较柱图、跨物种基准与消融图素材', ['柱状图', '基准', 'ablation']),
    'figure_brainteaser': ('组成分解、类别比较与改写/自纠正图稿素材', ['组成', '类别比较', 'self-correction']),
    'figure_VIGIL': ('雷达图、训练趋势、消融与概念图素材', ['雷达图', '训练趋势', '概念图']),
    'figure_ophthal_review': ('文献综述中的时间趋势与组成热图素材', ['时间趋势', '热图', '综述']),
    'figure_RNAGenScape': ('热图、优化比较与流形示意素材', ['热图', '性能比较', '流形']),
    'figure_Dispersion': ('三维球面与观测/思路概念图素材', ['球面', '概念图', '三维']),
    'figure_Cflows': ('扩散/轨迹、调控网络比较与消融素材', ['扩散', '轨迹', '消融']),
    'figure_FPGM': ('频率先验与分布动机图素材', ['分布', '频率先验', '动机']),
    'assets': ('部分手工制作的机制示意与结果图视觉素材', ['示意图', '视觉参考']),
}


def zip_member(archive, name, data, mode=0o644):
    info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    info.create_system = 3
    info.external_attr = (0o100000 | mode) << 16
    info.compress_type = zipfile.ZIP_DEFLATED
    archive.writestr(info, data)


def main():
    groups = defaultdict(list)
    for row in read_rows('transfer-plan.tsv'):
        if row['action'] == 'bundle-native':
            if '/ppt-master/' in row['source'] or '/paper2ppt/' in row['source']:
                raise ValueError('PPT materials must stay skill-owned')
            root, target, kind = native_collection(row['source'])
            assert target == row['project_target']
            groups[(root, target, kind)].append(row)
    modes = {row['path']: int(row['mode'], 8) for row in read_rows('paths.tsv')}
    manifest_path = DEST / 'provenance.json'
    manifest = json.loads(manifest_path.read_text())
    source_file_count = 0
    for (root, target, kind), rows in sorted(groups.items()):
        source_root = ROOT / root
        if kind != 'figure-example':
            raise ValueError('only research-figure collections are distributed')
        license_path = EVIDENCE / 'upstream-licenses/figures4papers-LICENSE.txt'
        license_info = json.loads((EVIDENCE / 'upstream-licenses/figures4papers-source.json').read_text())
        license_data = license_path.read_bytes()
        assert hashlib.sha256(license_data).hexdigest() == license_info['license_sha256']
        repo, author, license_name = 'https://github.com/ChenLiu-1996/figures4papers', 'Chen Liu', 'CC-BY-NC-4.0'
        summary, tags = FIGURE_SUMMARIES[source_root.name]
        tags = ['图稿素材', 'Python', 'figures4papers', *tags]
        purpose = '这些图稿和数值属于来源案例。阅读并适配版式、统计图形和标注方法；实际研究交付使用本研究的数据与条件。'
        origins = []
        imports = set()
        requires_tex = False
        local_modules = {Path(row['source']).stem for row in rows if row['source'].endswith('.py')}
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w') as archive:
            names = set()
            for row in sorted(rows, key=lambda item: item['source']):
                source, data = checked_source(row, 'source_sha256')
                if source.is_symlink():
                    raise ValueError(f'native source must not be a symlink: {source}')
                if source.suffix == '.py':
                    for node in ast.walk(ast.parse(data.decode('utf-8-sig'))):
                        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) and node.value.value is True:
                            requires_tex |= any(isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant) and t.slice.value == 'text.usetex' for t in node.targets)
                        if isinstance(node, ast.Import):
                            imports.update(alias.name.split('.')[0] for alias in node.names)
                        elif isinstance(node, ast.ImportFrom) and node.module:
                            imports.add(node.module.split('.')[0])
                mode = modes[row['source']]
                if source.stat().st_mode & 0o777 != mode:
                    raise ValueError(f'source mode drift: {source}')
                member = source.relative_to(source_root).as_posix()
                if member in names or Path(member).is_absolute() or '..' in Path(member).parts:
                    raise ValueError(f'unsafe/duplicate collection path: {member}')
                names.add(member)
                zip_member(archive, member, data, mode)
                origins.append({'source': row['source'], 'source_sha256': row['source_sha256'], 'source_revision': LOCAL_REV, 'member': member, 'mode': oct(mode)})
            if {'LICENSE.txt', 'SOURCE.md'} & names:
                raise ValueError(f'reserved collection member collision: {root}')
            zip_member(archive, 'LICENSE.txt', license_data)
            notice = f'# Source\n\n{author}: {repo}\n\nLicense: {license_name}.\n\nLocal source snapshot: {LOCAL_REV}; {root}.\nNative members copied without byte changes; metadata and this source/license notice added.\n'
            zip_member(archive, 'SOURCE.md', notice.encode())
        module_distributions = {'mpl_toolkits': 'matplotlib', 'dateutil': 'python-dateutil'}
        runtime = sorted({module_distributions.get(name, name) for name in imports - local_modules - sys.stdlib_module_names})
        relative = target.removeprefix('.research/')
        guide_relative = relative.removesuffix('.zip') + '.md'
        archive_name = Path(relative).name
        guide = '---\n' + metadata('写作方法和素材', summary, tags) + '\nasset: ' + json.dumps(archive_name, ensure_ascii=False) + '\n---\n\n'
        guide += f'{purpose}\n\n原生资料：[打开资料包]({archive_name})。\n\n'
        guide += '使用时先列出 ZIP 成员，阅读相关设计规范或脚本及来源说明，再在本次任务目录展开所选项目版本。不要直接执行未读的示例。保持包内路径；需要修改时编辑展开的原生文件，并将要复用的修订重新保存到项目资料包中。\n\n'
        guide += '运行依赖：' + ('、'.join(runtime) if runtime else '无代码依赖；按图像素材阅读') + '。这些依赖由当前任务环境提供，不包含在素材包中。\n\n'
        if requires_tex:
            guide += '原生脚本启用 `text.usetex`，还需要 LaTeX 工具链。缺少该环境时，可在任务副本中明确改用 Matplotlib mathtext；这属于排版适配，不代表原生 TeX 外观已验证。\n\n'
        guide += f'来源：[{author}]({repo})；许可：{license_name}（包内 LICENSE.txt）。本次只增加封装、元数据与来源说明，原生成员的字节及权限保留。\n'
        write(DEST / relative, buffer.getvalue())
        write(DEST / guide_relative, guide.encode())
        common = {'external_dependencies': ['LaTeX (text.usetex)'] if requires_tex else [], 'runtime_dependencies': runtime, 'origins': origins, 'license': license_name, 'attribution': author, 'source_repository': repo, 'license_source': license_info, 'changes': 'native members unchanged; deterministic ZIP packaging, metadata guide and bundled license/source notice'}
        manifest['sources'][relative] = {**common, 'role': 'asset', 'metadata_file': Path(guide_relative).name, 'archive_members': len(origins) + 2}
        manifest['sources'][guide_relative] = {**common, 'role': 'material', 'asset': archive_name, 'dependencies': [archive_name]}
        source_file_count += len(origins)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    print(f'{len(groups)} native collections, {source_file_count} original source files, metadata guides and bundled licenses materialized')


if __name__ == '__main__':
    main()
