"""Minimize an order-dependent pytest failure."""

import subprocess, sys, tempfile, shutil
from pathlib import Path
import xml.etree.ElementTree as ET


def summarize_orders(target: str, observations: list[dict]) -> dict[str, object]:
    """Summarize orders with prefix (test ID list) and failed (target boolean)."""
    groups = {}
    for row in observations:
        prefix = row["prefix"]
        if (
            not isinstance(prefix, list)
            or not all(isinstance(p, str) for p in prefix)
            or type(row["failed"]) != bool
        ):
            raise ValueError("Invalid observation")
        groups.setdefault(tuple(prefix), []).append(row["failed"])
    stable = [p for p, v in groups.items() if p and all(v)]
    isolated = groups.get((), [])
    supported = bool(isolated and not any(isolated) and stable)
    return dict(
        target=target,
        isolated_runs=len(isolated),
        order_evidence=supported,
        shortest_observed=list(min(stable, key=len)) if supported else None,
        unstable=[list(p) for p, v in groups.items() if len(set(v)) > 1],
        runs=len(observations),
    )


def main(args):
    if len(args) < 4 or args[0] != "--trusted":
        raise ValueError("--trusted PROJECT PREDECESSOR... TARGET")
    project = args[1]
    prefix = args[2:-1]
    target = args[-1]
    if len(prefix) > 20 or any("::" not in p or p.startswith("-") for p in args[2:]):
        raise ValueError("Use up to 20 explicit pytest node IDs")
    observations = []

    def probe(order):
        outcomes = []
        for _ in range(2):
            with tempfile.TemporaryDirectory() as d:
                root = Path(d) / "suite"
                shutil.copytree(
                    project,
                    root,
                    ignore=shutil.ignore_patterns(
                        ".venv", ".git", "__pycache__", ".pytest_cache"
                    ),
                )
                xml = Path(d) / "result.xml"
                proc = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "pytest",
                        "-q",
                        "--junitxml",
                        str(xml),
                        *order,
                        target,
                    ],
                    cwd=root,
                    capture_output=True,
                    text=True,
                    timeout=45,
                )
                if proc.returncode not in (0, 1):
                    raise ValueError(proc.stdout[-800:] + proc.stderr[-300:])
                cases = list(ET.parse(xml).iter("testcase"))
                if (
                    [c.get("name") for c in cases]
                    != [x.split("::")[-1] for x in [*order, target]]
                    or any(
                        c.find("error") is not None or c.find("skipped") is not None
                        for c in cases
                    )
                    or any(c.find("failure") is not None for c in cases[:-1])
                ):
                    raise ValueError("Unexpected order or invalid predecessor result")
                failed = cases[-1].find("failure") is not None
                observations.append(dict(prefix=order, failed=failed))
                outcomes.append(failed)
        return outcomes

    isolated = probe([])
    full = probe(prefix)
    if not any(isolated) and all(full):
        for p in prefix.copy():
            trial = prefix.copy()
            trial.remove(p)
            if trial and all(probe(trial)):
                prefix = trial
    return dict(summarize_orders(target, observations), observations=observations)


TOOLS = [summarize_orders]
