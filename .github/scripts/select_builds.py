"""Select PHP versions affected by a pull request or a verified main push."""

import json
import os
from pathlib import Path
import subprocess


def select_versions(paths, versions):
    """Return affected versions in their original order."""
    selected = set()
    for path in paths:
        if path in {'README.md', 'LICENSE', '.github/dependabot.yml'}:
            continue
        parts = path.split('/')
        if len(parts) >= 3 and parts[0] == 'php' and parts[1] in versions:
            selected.add(parts[1])
        else:
            # Shared or unknown build inputs can affect every image.
            return list(versions)
    return [version for version in versions if version in selected]


def changed_files(event_name, event, last_successful_push=None):
    """Return changed paths, or None to request a complete build."""
    if event_name == 'pull_request':
        pr = event['pull_request']
        revisions = f"{pr['base']['sha']}...{pr['head']['sha']}"
    elif event_name == 'push':
        # A pending publish can be replaced. Trust the diff only when the
        # previous tip completed successfully and is still in our history.
        if not last_successful_push or last_successful_push != event['before'] or event.get('forced'):
            return None
        revisions = f"{event['before']}..{event['after']}"
    else:
        return None
    result = subprocess.check_output(
        ['git', 'diff', '--name-only', '--no-renames', '-z', revisions, '--']
    )
    return [os.fsdecode(path) for path in result.split(b'\0') if path]


def main():
    versions = sorted(path.parent.name for path in Path('php').glob('[0-9]*/Dockerfile'))
    if not versions:
        raise RuntimeError('No supported PHP Dockerfiles found')
    event = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
    paths = changed_files(os.environ['GITHUB_EVENT_NAME'], event, os.getenv('LAST_SUCCESSFUL_PUSH'))
    selected = versions if paths is None else select_versions(paths, versions)
    matrix = {'version': selected}
    matrix_json = json.dumps(matrix, separators=(',', ':'))
    with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
        output.write(f'matrix={matrix_json}\n')
        output.write(f'has_changes={str(bool(selected)).lower()}\n')
    print(f'PHP versions to build: {", ".join(selected) or "none"}')


if __name__ == '__main__':
    main()
