import tempfile
from pathlib import Path
from engine import main, summarize_orders

SAMPLE = {
    "target": "b",
    "observations": [
        {"prefix": [], "failed": False},
        {"prefix": ["a"], "failed": True},
    ],
}


def benchmark():
    with tempfile.TemporaryDirectory() as t:
        file = Path(t) / "test_order.py"
        file.write_text(
            "state=[]\ndef test_noise(): pass\ndef test_write(): state.append(1)\ndef test_read(): assert not state\n"
        )
        args = [
            "--trusted",
            t,
            *["test_order.py::test_" + x for x in ["noise", "write", "read"]],
        ]
        result = main(args)
        assert result["shortest_observed"] == [args[3]]
        file.write_text(
            file.read_text().replace(
                "state.append(1)", "state.append(1); state.clear()"
            )
        )
        fixed = main(args)
        assert not fixed["order_evidence"] and not any(
            x["failed"] for x in fixed["observations"]
        )
        return dict(before=result, after=fixed)


def test_unstable():
    assert not summarize_orders(
        "b", SAMPLE["observations"] + [{"prefix": ["a"], "failed": False}]
    )["order_evidence"]


def test_no_control():
    assert not summarize_orders("b", SAMPLE["observations"][1:])["order_evidence"]
