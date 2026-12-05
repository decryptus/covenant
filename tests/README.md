# Collector regression tests

Run from the repository root in a dedicated Python environment:

```sh
python -m pip install .
python .github/scripts/check-test-collection.py --runner unittest tests .github/tests
python -m unittest discover -s tests -v
python -m unittest discover -s .github/tests -v
```

The suite is validated on Python 3.9 and 3.13. It uses real Covenant classes,
Prometheus serialization, generated DER certificates, temporary files and the
shipped YAML/Mako templates. Only the HTTP transport is mocked. It does not
require a running NGINX, Redis or RabbitMQ service, or Docker for the local Python suite. The filter tests require `jq` on Python 3.9+
(or `pyjq` on older interpreters). The original collector scenarios are not a full daemon or deployment test;
the additional runtime coverage is described below.

The tests cover:

- Binary certificate parsing and exception wrapping under Python 3.
- File allowlists and denylists, including non-ASCII filenames.
- Missing final filter results: replace the prior value or remove the metric,
  and recover on the next successful collection.
- Combined label filters: every configured inclusion must match, and any
  matching exclusion removes the label. Configurations that relied on a later
  regex overriding an earlier exclusion will behave differently.
- NGINX success, failure and recovery with the shipped template.
- Passing a configured HTTP timeout to Requests and emitting failure metrics
  when Requests raises `Timeout`.
- Preserving a configured HTTP URL when a query supplies another target.
- Default network timeouts in the shipped templates.
- Actionable startup and rejection logs for dynamic target policies, without
  exposing caller URLs or arbitrary exception contents.
- Denial of dynamic HTTP, Redis and TLS destinations before transport when the
  allow policy is omitted, empty or deny-only; explicit wildcard compatibility
  with exclusion precedence, fixed-destination priority and HTTP redirects.
- Process-isolated loading of 60 YAML metric/probe endpoints and 240 destination
  decisions, covering inline/imported lists, empty imports, wildcard opt-in and
  combined exclusions.
- Dynamic file targets using a temporary registry without modifying the
  endpoint's persistent registry.

The suite also exercises `CollectionService` using real queues and concurrent
callers: successful results, plugin errors, bounded waits, late/duplicate callbacks,
submission failures and invalid timeout settings. The runtime smoke tests start an
actual HTTPdis listener in an isolated subprocess, load relative YAML imports,
start real filestat metric/probe plugins, scrape all shipped route aliases, verify
400/404/500/504 responses, and invoke the DWho SIGTERM stop hooks. Both legacy YAML
without `result_timeout` and an explicit short deadline are covered.

The HTTP route fixture does not invoke `bin/covenant`, drop privileges, daemonize,
or test PID-file ownership. Existing plugin worker threads are daemon threads;
this verifies HTTP shutdown and stop-hook invocation, not cooperative cancellation
of every backend operation. No external backend or Docker daemon is required.

The Docker workflow runs the same discovery against the built Python 3.13/trixie
image, including its installed package and dependencies. TLS test certificates
include the identifiers and CA key usage required by Python 3.13 strict validation.

DWho 0.3.61 provides the `asyncore` compatibility dependency and an importlib-based
loader for Python 3.12. Passing these collector tests alone must not be taken as
full daemon or deployment validation on that interpreter.

Compatibility facade tests additionally cover original signatures and error/result
shapes, subclass overrides used by the HTTP handlers, result mapping writes,
concurrent split calls, abandoned-call expiry and late callbacks after consumption
or timeout. These facades retain bounded waits; they do not restore indefinite
result retention or concrete-dict identity.


On Linux with the full CLI dependencies (including jq, or pyjq on legacy Python), daemon startup tests
exercise foreground and detached bind failures, missing service identities and
the live process UID, GID and supplementary groups. The Docker workflow runs
these against the installed executable as root with an inherited root group.


The `pyjq` filter tests exercise the real jq.py engine: first/all/one/compile,
empty and multiple results, defaults, `$x` variables, label variable resolution,
script substitution, invalid functions and rejected `url`/`opener` arguments.
An isolated import with jq unavailable verifies the legacy pyjq delegation path
without changing the process-wide filter registry. This fallback contract test
does not constitute execution on Python 2.7.

Run the collection guard and both discovery roots on Python 3.13 and 3.9.
The Docker workflow additionally executes the suite outside the source checkout
against the installed package. Distribution checks validate the dependency
markers from `requirements.txt`, which `setup.py` uses directly; `setup.yml`
continues to declare Python >=2.7.
