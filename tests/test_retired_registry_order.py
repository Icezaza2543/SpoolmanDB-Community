import json
import subprocess

from scripts.retired_ids import serialize_registry


def test_registry_serialization_orders_only_retired_keys():
    data = {"version": 1, "retired": {"z": {"ref": "é"}, "a": {"ref": "a"}}}
    output = serialize_registry(data)
    assert list(json.loads(output)["retired"]) == ["a", "z"]
    assert json.loads(output) == data
    assert output.endswith("\n") and "\r" not in output


def test_separate_brand_inserts_merge_from_same_base(tmp_path):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(tmp_path), *args], text=True).strip()

    path = tmp_path / "retired_ids.json"
    retired = {f"{brand}_{i}": {"ref": str(i)}
               for brand in ("esun", "flashforge") for i in range(8)}

    def commit(entries, message):
        path.write_bytes(serialize_registry({"version": 1, "retired": entries}).encode())
        git("add", path.name)
        git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-qm", message)
        return git("rev-parse", "HEAD")

    git("init", "-q")
    base = commit(retired, "base")
    esun = commit({**retired, "esun_3_new": {"ref": "eSUN rename"}}, "eSUN")
    git("switch", "--detach", base)
    flashforge = commit({**retired, "flashforge_3_new": {"ref": "FlashForge rename"}}, "FlashForge")
    tree = git("merge-tree", "--write-tree", esun, flashforge)
    merged = json.loads(git("show", f"{tree}:{path.name}"))["retired"]
    assert set(merged) == {*retired, "esun_3_new", "flashforge_3_new"}
    assert list(merged) == sorted(merged)
