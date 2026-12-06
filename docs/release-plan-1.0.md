# Covenant 1.0 release record

**Status: released and qualified — 6 December 2026.**

Covenant 1.0.0 is published. The external migration-feedback gate was explicitly
waived by the project owner after reviewing the internal qualification evidence.

## Security behavior

Stable 1.0.0 makes caller-selected HTTP, Redis and TLS destinations fail closed
when the effective allow policy is omitted or empty. The rejection occurs before
network I/O. Explicit local and imported allow rules, wildcard opt-in,
exclusion precedence, fixed administrator-configured destinations and separate
credential policies are preserved.

The stable diagnostics are:

- `COVENANT_DYNAMIC_TARGETS_DISABLED` for enabled dynamic endpoints without
  effective allow rules;
- `COVENANT_DESTINATION_DENIED` for a rejected collection.

Messages explain the remedy without exposing caller URLs or credentials.

## Final qualification

The exact release-preparation commit
`bfe30cd38191191e5c87619435a9ee90f452a397` passed
[Docker Hub workflow #187](https://github.com/decryptus/covenant/actions/runs/47665052352):

- application test suite in the built Docker image;
- release-selection helper tests (20 collected, 19 passed, 1 intentional skip);
- wheel and sdist build, strict Twine check and installed-distribution validation;
- Sphinx 9.2 documentation build with warnings treated as errors;
- retained tested Docker image and Python distribution artifacts.

The initial documentation CI attempt exposed a Python 3.11 / Sphinx 9.2
compatibility mismatch. The workflow was corrected to use Python 3.13 for
Sphinx, and the final qualification passed.

## Publication

The stable release was published through the existing GitHub Actions workflow
after PR [#88](https://github.com/decryptus/covenant/pull/88) was merged.

- GitHub Release: [v1.0.0](https://github.com/decryptus/covenant/releases/tag/v1.0.0)
- PyPI: [covenant 1.0.0](https://pypi.org/project/covenant/1.0.0/)
- Docker Hub: [decryptus/covenant](https://hub.docker.com/r/decryptus/covenant/tags), tags `1.0.0` and `latest`

The Docker tags `1.0.0` and `latest` were verified to reference the same
image digest. The publication workflow completed successfully:
[workflow #188](https://github.com/decryptus/covenant/actions/runs/47665461801).

## Deployment scope

No OVH installation of Covenant exists at this time. Therefore no OVH upgrade,
server restart or deployment is required for this release.

The public Atraxis demonstration continues to use its fixed HTTP destination.
Its live metrics endpoint was checked after publication and returned seven
containers with a successful collection. No demo redeployment was required
for the Covenant release.

This release record closes the 1.0.0 publication work. Any future installation
or deployment is a separate task and should be planned only when a target
environment is introduced.
