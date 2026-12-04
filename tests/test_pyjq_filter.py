"""Keep the public pyjq filter contract while using the real jq.py engine."""
import subprocess
import sys
import textwrap
import unittest
from unittest.mock import Mock

from covenant.classes.filters import FILTERS
from covenant.filters.fpyjq import CovenantPyJqFilter


class PyJqFilterTests(unittest.TestCase):
    def test_default_function_and_public_name(self):
        self.assertEqual(CovenantPyJqFilter.FILTER_NAME, 'pyjq')
        self.assertIs(FILTERS['pyjq'], CovenantPyJqFilter)
        self.assertEqual(CovenantPyJqFilter(script='.value')({'value': 42}), 42)

    def test_first(self):
        self.assertEqual(CovenantPyJqFilter(script='.[]', func='first')([41, 42]), 41)

    def test_first_empty_returns_none(self):
        self.assertIsNone(CovenantPyJqFilter(script='empty')(42))

    def test_first_empty_returns_configured_default(self):
        self.assertEqual(CovenantPyJqFilter(script='empty', default=42)(None), 42)

    def test_first_null_does_not_use_default(self):
        self.assertIsNone(CovenantPyJqFilter(script='null', default=42)(None))

    def test_all(self):
        self.assertEqual(CovenantPyJqFilter(script='.[]', func='all')([41, 42]), [41, 42])

    def test_all_empty(self):
        self.assertEqual(CovenantPyJqFilter(script='empty', func='all')(None), [])

    def test_one(self):
        self.assertEqual(CovenantPyJqFilter(script='.[]', func='one')([42]), 42)

    def test_one_null_is_a_result(self):
        self.assertIsNone(CovenantPyJqFilter(script='null', func='one')(None))

    def test_one_empty(self):
        with self.assertRaisesRegex(IndexError, '^Result of jq is empty$'):
            CovenantPyJqFilter(script='empty', func='one')(None)

    def test_one_multiple(self):
        with self.assertRaisesRegex(IndexError, '^Result of jq have multiple elements$'):
            CovenantPyJqFilter(script='.[]', func='one')([41, 42])

    def test_compile(self):
        program = CovenantPyJqFilter(script='.value + $x', vars={'x': 1}, func='compile')()
        self.assertEqual(program.input_value({'value': 41}).first(), 42)
        self.assertEqual(program.input_value({'value': 42}).all(), [43])

    def test_variables(self):
        for func, expected in (('first', 42), ('all', [42]), ('one', 42)):
            with self.subTest(func=func):
                result = CovenantPyJqFilter(script='.value + $x', vars={'x': 1}, func=func)
                self.assertEqual(result({'value': 41}), expected)

    def test_label_variables_and_script_substitution(self):
        label = Mock()
        label.vars.return_value = {'x': 1, 'field': 'value'}
        result = CovenantPyJqFilter(script='.{{field}} + $x', vars={'x': 100})
        self.assertEqual(result({'value': 41}, label), 42)
        label.vars.return_value = {'x': 2, 'field': 'other'}
        self.assertEqual(result({'other': 40}, label), 42)

    def test_disallowed_function(self):
        with self.assertRaisesRegex(ValueError, "^pyjq function not allowed: 'apply'$"):
            CovenantPyJqFilter(script='.', func='apply')

    def test_remote_arguments_are_rejected_even_when_null(self):
        for func in ('first', 'all', 'one', 'compile'):
            for name, value in (('url', 'https://example.com/data'), ('url', None),
                                ('opener', Mock()), ('opener', None)):
                with self.subTest(func=func, name=name, value=value):
                    with self.assertRaisesRegex(ValueError, 'jq.py.*remote JSON retrieval'):
                        CovenantPyJqFilter(script='.', func=func, **{name: value})
                    if name == 'opener' and value is not None:
                        value.assert_not_called()

    def test_invalid_script_is_not_hidden(self):
        with self.assertRaises(ValueError):
            CovenantPyJqFilter(script='[')(None)

    def test_runtime_error_is_not_hidden_by_default(self):
        with self.assertRaises(ValueError):
            CovenantPyJqFilter(script='error("failure")', default=42)(None)

    def test_unknown_argument_is_not_ignored(self):
        with self.assertRaises(TypeError):
            CovenantPyJqFilter(script='.', typo=True)(42)

    def test_legacy_import_and_delegation_in_isolated_process(self):
        # Force the missing-jq import path without changing global registries here.
        code = textwrap.dedent('''
            import sys
            import types
            sys.modules['jq'] = None
            legacy = types.ModuleType('pyjq')
            calls = []
            def make_function(name):
                def invoke(**kwargs):
                    calls.append((name, kwargs))
                    return name
                return invoke
            for name in ('all', 'first', 'one', 'compile'):
                setattr(legacy, name, make_function(name))
            sys.modules['pyjq'] = legacy
            from covenant.filters.fpyjq import CovenantPyJqFilter, jq
            assert jq is None
            for name in ('all', 'first', 'one', 'compile'):
                result = CovenantPyJqFilter(func=name, script='.{{field}} + $x',
                    vars={'field': 'value', 'x': 1}, url='legacy-url', opener='legacy-opener')
                assert result({'value': 41}) == name
                assert calls[-1] == (name, {'script': '.value + $x',
                    'vars': {'field': 'value', 'x': 1}, 'url': 'legacy-url',
                    'opener': 'legacy-opener', 'value': {'value': 41}})
            assert CovenantPyJqFilter(script='.')(42) == 'first'
            try:
                CovenantPyJqFilter(script='.', func='apply')
            except ValueError as error:
                assert str(error) == "pyjq function not allowed: 'apply'"
            else:
                raise AssertionError('disallowed function accepted')
        ''')
        result = subprocess.run([sys.executable, '-c', code], stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, universal_newlines=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stdout)
