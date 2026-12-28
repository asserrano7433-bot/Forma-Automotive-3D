# Contributing to Forma Automotive 3D

## Workflow
1. Branch from the current target branch for each change. Use `feat/`, `fix/`, or `chore/` prefixes.
2. Keep changes focused and preserve source/reference assets.
3. Add or update regression tests when modifying reconstruction, material handling, or GLB I/O.
4. Run `python -m unittest discover -p 'test_*.py' -v` in an environment with the package dependencies installed.
5. Verify install, CLI, GUI and browser behavior on the target platform when those components change.
6. Create a pull request that describes the change, test results, remaining limitations and any breaking changes.

## Version policy
`pyproject.toml` is the source for the installable Python version on a branch. Version numbers in legacy ZIPs/wheels and README history are historical references. Do not declare a new release merely because an upgrade branch exists.

## Safety
Do not commit credentials, API keys, model weights with incompatible licenses, private reference photographs, or generated caches. Never rewrite published history or remove a release branch as part of routine cleanup.
