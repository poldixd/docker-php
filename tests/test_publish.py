import os
from pathlib import Path
import subprocess
import tempfile
import unittest


PUBLISH = Path(__file__).resolve().parents[1] / '.github/scripts/publish.sh'


class PublishTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.digests = self.root / 'digests'
        self.digests.mkdir()
        self.calls = self.root / 'calls'
        self.expected = []
        for index, tag in enumerate(['8.3', '8.3-chromium', '8.5', '8.5-chromium']):
            refs = []
            for offset, arch in enumerate(['amd64', 'arm64']):
                digest = f'sha256:{index * 2 + offset:064x}'
                (self.digests / f'{tag}-{arch}.txt').write_text(digest + '\n')
                refs.append('poldixd/php@' + digest)
            self.expected.append(f'buildx imagetools create --tag poldixd/php:{tag} {" ".join(refs)}')

    def publish(self, behavior='exit 0'):
        docker = self.root / 'docker'
        docker.write_text('#!/bin/sh\necho "$*" >> "$RUNNER_TEMP/calls"\n' + behavior)
        docker.chmod(0o755)
        sleep = self.root / 'sleep'
        sleep.write_text('#!/bin/sh\necho "sleep $1" >> "$RUNNER_TEMP/calls"\n')
        sleep.chmod(0o755)
        return subprocess.run(
            ['bash', str(PUBLISH)], capture_output=True, text=True,
            env={**os.environ, 'RUNNER_TEMP': str(self.root), 'PHP_VERSIONS': '8.3 8.5',
                 'PATH': f'{self.root}:/usr/bin:/bin'},
        )

    def test_publishes_separate_tags_with_matching_architectures(self):
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls.read_text().splitlines(), self.expected)

    def test_incomplete_or_invalid_set_publishes_nothing(self):
        path = self.digests / '8.5-chromium-arm64.txt'
        path.unlink()
        self.assertNotEqual(self.publish().returncode, 0)
        path.write_text('broken\n')
        self.assertNotEqual(self.publish().returncode, 0)
        self.assertFalse(self.calls.exists())

    def test_rate_limit_retries_same_tag(self):
        result = self.publish("""
if [ ! -f retried ]; then
    touch retried
    echo 'Too Many Requests' >&2
    exit 1
fi
""")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls.read_text().splitlines(),
                         [self.expected[0], 'sleep 30', *self.expected])

    def test_other_failure_is_reported_without_retrying(self):
        result = self.publish('[ "$5" != "poldixd/php:8.3" ]')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.calls.read_text().splitlines(), self.expected)
