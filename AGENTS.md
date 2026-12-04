# Agent entry point — valo-function-fabric

`src/` defines the versioned function, graph and type-refinement contracts; `examples/demo.py` exercises structural compatibility. Read [README.md](README.md) for project scope.

## Verify locally

Use Python 3.11+ from a clean checkout. Run only the fixture commands below; report the exact revision, results and any skips.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest -q
python examples/demo.py
```

## Boundaries

Do not treat a compatible type as factual verification or permission. This extract is declarative and does not include runtime execution, private adapters, or effect authorization.
