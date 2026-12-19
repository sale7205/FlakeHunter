# FlakeHunter

**Isolate order-dependent pytest failures with repeated replays.**

[Quickstart](#quickstart) · [Measured results](benchmark.json) · [Skill](plugin/skills/flake-hunter/SKILL.md) · [Source](plugin/engine.py) · [MIT](LICENSE)

## Quickstart

From this folder on macOS or Linux, run the bundled example.

```sh
./run benchmark
```

The fixture isolated test_write as the predecessor that broke test_read. All four follow-up replays passed after the fixture cleared shared state. The [fixture](plugin/checks.py) uses synthetic inputs. These checks exercise deterministic logic. They do not measure live model quality.

## Use your own data

```sh
./run --trusted ./project test_state.py::test_seed test_state.py::test_read
```

Use trusted projects only. Fresh copies isolate local file changes but do not sandbox code. Runs each order twice, using greedy removal for up to 20 predecessors. This is evidence for order dependence, not proof of global minimality or a detector for every timing issue. The last node ID is the target.

## Codex skill and MCP server

```sh
codex plugin marketplace add "$PWD"
codex plugin add flake-hunter@flake-hunter-tools
```

Start a new session and ask the agent to use `$flake-hunter`. For another MCP client use the absolute path to `run` as the command and `["serve"]` as arguments. The MCP interface accepts structured data. File handling and local execution belong to the CLI. Your host model supplies the reasoning.

Use summarize_orders with a target ID and observations containing prefix lists and failed booleans.

Run the target alone and after the suspected predecessors. Keep the same environment and test IDs. Check mixed results before attributing causation. Drop unnecessary predecessors, inspect shared globals or fixtures and retest after restoring state. Report the shortest observed failing prefix and repetition counts.

## Development

Use Python 3 with venv and pip or an existing uv installation. On first launch the script installs uv locally if needed. uv resolves a compatible Python runtime and installs the locked packages. Initial setup needs network access. No model key is required for the CLI.

```sh
./run test
./run benchmark
```

The tests exercise the benchmark, edge cases and a real client connected to the server over stdio. CI runs the suite on Linux and compares benchmark output with the committed report.
