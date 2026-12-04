# VALO Function Fabric — function contracts

Typed, versioned function descriptions, graph and pack schemas, and type-refinement compatibility checks. This extract is a declarative contract library, not a compiler, execution runtime, permission system or proof of value. No private adapters, workflow runtime, deployment or business-specific functions are included.

## Quick start

```sh
git clone https://github.com/rrglab/valo-function-fabric.git
cd valo-function-fabric
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest -q
python examples/demo.py
```

Python 3.11+. Structural type compatibility does not establish factual verification or authorization. The source version is 1.1.0; the public extract exposes only the contracts and type modules.

Apache-2.0. AI agents: start with [AGENTS.md](AGENTS.md).
