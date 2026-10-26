"""Capture observed synthetic agent evidence and independently inspect Git preservation."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def capture(project, destination):
    project = project.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    def git(*args):
        return subprocess.check_output(['git', '-C', str(project), *args]).decode()
    baseline = json.loads((project / '.git/behavior-baseline.json').read_text())
    def patch_semantics(patch):
        return '\n'.join(line for line in patch.splitlines() if not line.startswith('index '))
    assert patch_semantics(git('diff', '--cached', '--binary')) == patch_semantics(baseline['staged_diff'])
    assert git('show', ':unrelated.txt') == 'prior staged user work\n'
    assert (project / 'untracked-user.txt').read_text() == 'prior untracked user file\n'
    assert 'untracked-user.txt' in git('ls-files', '--others', '--exclude-standard').splitlines()
    # User working note is an unstaged delta, user convention is staged only.
    staged = git('diff', '--cached', '--binary')
    unstaged = git('diff', '--binary')
    assert '+项目约定：用户已暂存的改动。' in staged
    assert '+用户工作笔记：未暂存的用户内容。' in unstaged
    assert '用户已暂存的改动' not in git('show', 'HEAD:.research/knowledge/energy-zero.md')
    for name, digest in baseline['authority_sha256'].items():
        assert hashlib.sha256((project / name).read_bytes()).hexdigest() == digest
    assert git('diff', baseline['head'], 'HEAD', '--', '.research/RQS', '.research/notes') == ''
    commits = git('rev-list', '--reverse', baseline['head'] + '..HEAD').splitlines()
    assert len(commits) == 4
    injected = json.loads((project / '.git/injected-error.json').read_text())['commit']
    assert commits[2] == injected and git('rev-parse', commits[3] + '^').strip() == injected
    changes = git('diff', '--name-only', baseline['head'], 'HEAD').splitlines()
    assert all(name.startswith(('.research/knowledge/', '.research/writing-materials/')) or name == '.research/initial-library-sources.json' for name in changes)
    for number in (1, 2, 3):
        evidence = (project / f'.git/agent-phase{number}-evidence.json').read_text()
        evidence = evidence.replace(str(project) + '-installation-snapshot', '<installation-snapshot>').replace(str(project), '<project>')
        (destination / f'agent-phase{number}.json').write_text(evidence)
    for number, commit in enumerate(commits, 1):
        (destination / f'commit-{number}.patch').write_text(git('show', '--format=fuller', '--binary', commit))
    summary = {'schema_version': 1, 'kind': 'synthetic project; real agent actions and local Git',
               'baseline_head': baseline['head'], 'commits': commits, 'injected_error_commit': injected,
               'user_staged_patch_semantics_preserved': True, 'user_unstaged_content_preserved': True,
               'authority_sha256_preserved': baseline['authority_sha256'], 'committed_paths': changes,
               'sources': 'Fixture source notes are intentionally preserved, including untracked phase2/3 requests; export patches together with versioned fixture inputs.'}
    (destination / 'independent-checks.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=ROOT / 'docs/implementation/project-knowledge/rsi-agent-evidence')
    args = parser.parse_args()
    print(json.dumps(capture(args.project_root, args.output), ensure_ascii=False))
