"""Copy research-figure previews with metadata; PPT materials remain skill-owned."""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import quote

from materialize_project_knowledge_seed import (
    DEST, LOCAL_REV, checked_source, metadata, read_rows, write,
)


def main():
    manifest_path = DEST / 'provenance.json'
    manifest = json.loads(manifest_path.read_text())
    modes = {row['path']: row['mode'] for row in read_rows('paths.tsv')}
    count = 0
    for row in read_rows('transfer-plan.tsv'):
        if row['consumer_owner'] != 'prl-figure' or not row['project_target'] or row['action'] == 'bundle-native':
            continue
        if Path(row['source']).suffix != '.png':
            continue
        source, data = checked_source(row, 'source_sha256')
        assert data.startswith(b'\x89PNG\r\n\x1a\n'), source
        relative = row['project_target'].removeprefix('.research/')
        guide_relative = relative + '.md'
        asset_name = Path(relative).name
        meta = metadata('写作方法和素材', '科研图稿视觉参考：' + source.stem, ['科研图稿', source.parent.name, source.stem])
        guide = '---\n' + meta + '\nasset: ' + json.dumps(asset_name, ensure_ascii=False) + '\n---\n\n'
        guide += f'原生素材：[{asset_name}]({asset_name})。\n\n![视觉参考]({asset_name})\n\n'
        guide += '图像是来源示例或比较素材，不能当作当前研究的证据。\n\n'
        url = 'https://github.com/donkeyEEE/vibe-dft/blob/' + LOCAL_REV + '/' + quote(row['source'])
        guide += f'来源：[{row["source"]}]({url})。本次只增加伴随元数据，原生素材字节及权限保持。\n'
        # Earlier development snapshots used a generic label. Change only that
        # known generated text, preserving the immutable image source.
        path = DEST / guide_relative
        if path.exists():
            old = path.read_text()
            old = old.replace('视觉参考：', '科研图稿视觉参考：').replace('tags: ["视觉参考",', 'tags: ["科研图稿",')
            path.write_text(old)
        write(DEST / relative, data, int(modes[row['source']], 8))
        write(path, guide.encode())
        common = {'source': row['source'], 'source_sha256': row['source_sha256'], 'source_revision': LOCAL_REV, 'source_mode': modes[row['source']], 'changes': 'source bytes unchanged; companion metadata/reading guide added'}
        manifest['sources'][relative] = {**common, 'role': 'asset', 'metadata_file': Path(guide_relative).name}
        manifest['sources'][guide_relative] = {**common, 'role': 'material', 'asset': asset_name, 'dependencies': [asset_name]}
        count += 1
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    print(f'{count} research-figure previews with companion metadata; PPT source materials retained')


if __name__ == '__main__':
    main()
