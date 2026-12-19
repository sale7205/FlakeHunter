![FlakeHunter — Order-dependent pytest failures](docs/banner.svg)

[![Checks](https://github.com/sale7205/FlakeHunter/actions/workflows/test.yml/badge.svg)](https://github.com/sale7205/FlakeHunter/actions/workflows/test.yml)
![Python](https://img.shields.io/badge/Python-3.12--3.14-376998)
[![MCP](https://img.shields.io/badge/MCP-stdio-246b64)](#codex-and-mcp)
[![MIT](https://img.shields.io/badge/license-MIT-56647a)](LICENSE)

Replay a failing pytest order, remove unrelated predecessors and identify the shortest failing sequence observed. FlakeHunter records each replay so you can inspect the evidence.

[Quickstart](#quickstart) · [Benchmark](#benchmark) · [CLI](#cli) · [Codex and MCP](#codex-and-mcp) · [Source](plugin/engine.py)

## Quickstart

Run the self-contained example on macOS or Linux with Git and either uv or Python 3 with pip and venv.

```sh
git clone https://github.com/sale7205/FlakeHunter.git
cd FlakeHunter
./run benchmark
```

The first run downloads locked dependencies and sets up a local environment. The launcher installs uv locally if needed. The CLI works without a model or API key.

## Benchmark

### Why does a test pass on its own?

In the fixture, `test_write` appends to shared state. The reader expects that state to be empty.

| Order before the fix | Reader failures |
| --- | ---: |
| Read alone | 0/2 |
| Noise → write → read | 2/2 |
| Write → read | **2/2** |

Removing the noise test preserves the failure. Once the writer clears its state, the isolated and full-order checks pass on all four replays. Two repetitions provide a starting point for investigation.

[Raw JSON](benchmark.json) · [Reproduce the fixture](plugin/checks.py)

The benchmark uses synthetic inputs to test deterministic behavior. It does not measure model accuracy.

## CLI

```sh
./run --trusted ./project test_state.py::test_seed test_state.py::test_read
```

Use trusted projects only. Fresh copies isolate local file changes but do not sandbox code. Runs each order twice, using greedy removal for up to 20 predecessors. This is evidence for order dependence, not proof of global minimality or a detector for every timing issue. The last node ID is the target.

## Codex and MCP

From the repository root, install the [Codex skill](plugin/skills/flake-hunter/SKILL.md) and its local MCP server together.

```sh
codex plugin marketplace add "$PWD"
codex plugin add flake-hunter@flake-hunter-tools
```

In a new session, try this prompt.

> Use `$flake-hunter` to find the shortest observed order that breaks the reader, inspect shared state and report the replay counts before and after cleanup.

Use `summarize_orders` with a target ID and observations containing prefix lists and failed booleans.

Other MCP clients can start the server over stdio with this configuration. Replace the path with the absolute location of your checkout.

```json
{
  "mcpServers": {
    "flake-hunter": {
      "command": "/absolute/path/to/FlakeHunter/run",
      "args": [
        "serve"
      ]
    }
  }
}
```

The MCP tools process structured inputs. Use the CLI for local files and the host model for interpretation.

## Development

```sh
./run test
./run benchmark > result.json
diff -u benchmark.json result.json
```

The [test suite](plugin/test_plugin.py) connects a real MCP client over stdio. [CI](.github/workflows/test.yml) also checks that the generated results match the committed benchmark on Linux.
