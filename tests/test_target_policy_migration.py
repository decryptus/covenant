"""Exercise YAML migration with process-isolated registries and signal hooks."""
import subprocess
import sys
import textwrap
import unittest


class TargetPolicyMigrationTests(unittest.TestCase):
    def test_yaml_policies_for_network_metrics_and_probes(self):
        script = textwrap.dedent('''
            from pathlib import Path
            import tempfile
            from types import SimpleNamespace
            import yaml
            from covenant.classes import config
            from covenant.plugins import http, predis, pssl

            count = 0
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                endpoints = {}
                expected = {}
                for plugin, scheme in (('http', 'https'), ('redis', 'redis'), ('ssl', 'tls')):
                    allowed = scheme + '://allowed.test'
                    denied = scheme + '://denied.test'
                    extra = scheme + '://extra.test'
                    outside = scheme + '://outside.test'
                    allow_file = plugin + '-allowed.yml'
                    deny_file = plugin + '-denied.yml'
                    (root / allow_file).write_text(yaml.safe_dump([allowed, denied]))
                    (root / deny_file).write_text(yaml.safe_dump([denied]))
                    (root / 'empty.yml').write_text('[]')
                    (root / 'wildcard.yml').write_text("- '*'\\n")
                    policies = (
                        ({}, (False, False, False, False)),
                        ({'allowed_targets': []}, (False, False, False, False)),
                        ({'disallowed_targets': [denied]}, (False, False, False, False)),
                        ({'import_disallowed_targets': deny_file}, (False, False, False, False)),
                        ({'import_allowed_targets': 'empty.yml'}, (False, False, False, False)),
                        ({'allowed_targets': [allowed, denied], 'disallowed_targets': [denied]},
                         (True, False, False, False)),
                        ({'import_allowed_targets': allow_file, 'allowed_targets': [extra],
                          'import_disallowed_targets': deny_file, 'disallowed_targets': [extra]},
                         (True, False, False, False)),
                        ({'allowed_targets': ['*'], 'import_disallowed_targets': deny_file},
                         (True, False, True, True)),
                        ({'import_allowed_targets': 'wildcard.yml', 'disallowed_targets': [denied]},
                         (True, False, True, True)),
                        ({'import_allowed_targets': 'empty.yml', 'allowed_targets': [allowed]},
                         (True, False, False, False)),
                    )
                    for kind in ('metrics', 'probes'):
                        for index, (policy, results) in enumerate(policies):
                            name = '%s-%s-%d' % (plugin, kind, index)
                            endpoints[name] = dict(policy, plugin=plugin,
                                                   **{kind: [{'name': 'status', 'collects': []}]})
                            expected[name] = tuple(zip((allowed, denied, extra, outside), results))
                path = root / 'covenant.yml'
                path.write_text(yaml.safe_dump({'general': {}, 'endpoints': endpoints}))
                config.load_conf(str(path), SimpleNamespace())
                for name, results in expected.items():
                    policy = config.ENDPOINTS[name].allowed_targets
                    for url, result in results:
                        assert policy.allows(url) == result, (name, url, result)
                        count += 1
            print('validated %d destination decisions across %d YAML endpoints' % (count, len(expected)))
        ''')
        result = subprocess.run([sys.executable, '-c', script], capture_output=True,
                                text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('validated 240 destination decisions across 60 YAML endpoints', result.stdout)
