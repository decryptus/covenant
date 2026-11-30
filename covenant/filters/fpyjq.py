# -*- coding: utf-8 -*-
# Copyright (C) 2018-2022 fjord-technologies
# SPDX-License-Identifier: GPL-3.0-or-later
"""covenant.filters.fpyjq"""

import logging

try:
    import jq
except ImportError:
    jq = None
    import pyjq

from covenant.classes.filters import CovenantFilterBase, FILTERS

LOG = logging.getLogger('covenant.filters.pyjq')

_ALLOWED_FUNCTIONS = ('all',
                      'compile',
                      'first',
                      'one')
_REMOTE_ARGUMENTS = ('url', 'opener')


def _jq_all(script, value=None, vars=None):
    return jq.compile(script, args=vars).input_value(value).all()


def _jq_first(script, value=None, vars=None, default=None):
    try:
        return jq.compile(script, args=vars).input_value(value).first()
    except StopIteration:
        return default


def _jq_one(script, value=None, vars=None):
    results = _jq_all(script, value, vars)
    if not results:
        raise IndexError("Result of jq is empty")
    if len(results) != 1:
        raise IndexError("Result of jq have multiple elements")
    return results[0]


def _jq_compile(script, value=None, vars=None):
    return jq.compile(script, args=vars)


_JQ_FUNCTIONS = {'all': _jq_all,
                 'first': _jq_first,
                 'one': _jq_one,
                 'compile': _jq_compile}


class CovenantPyJqFilter(CovenantFilterBase):
    FILTER_NAME = 'pyjq'

    def init(self):
        func        = self.kwargs.get('func') or 'first'
        self._fargs = self.kwargs

        if 'func' in self._fargs:
            del self._fargs['func']

        if func not in _ALLOWED_FUNCTIONS:
            raise ValueError("pyjq function not allowed: %r" % func)

        if jq is None:
            self._func = getattr(pyjq, func)
        else:
            for argument in _REMOTE_ARGUMENTS:
                if argument in self._fargs:
                    raise ValueError(
                        "pyjq filter argument %r is not supported by jq.py: "
                        "remote JSON retrieval is unavailable; pass collected JSON as value"
                        % argument)
            self._func = _JQ_FUNCTIONS[func]

    def run(self):
        self._fargs['value'] = self.value

        if 'vars' not in self._fargs:
            self._fargs['vars'] = {}

        fargs           = self._fargs.copy()
        fargs['vars']   = self.get_vars(fargs['vars'])
        fargs['script'] = self.build_args(fargs['script'], fargs['vars'])

        return self._func(**fargs)


if __name__ != "__main__":
    def _start():
        FILTERS.register(CovenantPyJqFilter)
    _start()
