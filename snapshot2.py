#!/usr/bin/env python3
"""Snapshot testing framework."""
import json, os, hashlib

class SnapshotStore:
    def __init__(self, path="__snapshots__"):
        self.path = path
        self._data = {}
        if os.path.exists(path):
            with open(path) as f:
                self._data = json.load(f)

    def save(self):
        with open(self.path, "w") as f:
            json.dump(self._data, f, indent=2, sort_keys=True)

    def match(self, name, value, update=False):
        serialized = json.dumps(value, indent=2, sort_keys=True, default=str)
        if name not in self._data or update:
            self._data[name] = serialized
            self.save()
            return True, "new snapshot"
        if self._data[name] == serialized:
            return True, "match"
        return False, f"mismatch:\nExpected:\n{self._data[name]}\nGot:\n{serialized}"

    def list_snapshots(self):
        return list(self._data.keys())

    def delete(self, name):
        if name in self._data:
            del self._data[name]
            self.save()

def assert_snapshot(store, name, value):
    ok, msg = store.match(name, value)
    if not ok:
        raise AssertionError(f"Snapshot {name}: {msg}")

if __name__ == "__main__":
    store = SnapshotStore("/tmp/test_snapshots.json")
    assert_snapshot(store, "greeting", {"hello": "world"})
    print(f"Snapshots: {store.list_snapshots()}")

def test():
    import tempfile
    path = tempfile.mktemp(suffix=".json")
    try:
        store = SnapshotStore(path)
        # New snapshot
        ok, msg = store.match("test1", {"a": 1, "b": [2, 3]})
        assert ok
        # Match existing
        ok, msg = store.match("test1", {"a": 1, "b": [2, 3]})
        assert ok and msg == "match"
        # Mismatch
        ok, msg = store.match("test1", {"a": 1, "b": [2, 4]})
        assert not ok and "mismatch" in msg
        # Update
        ok, msg = store.match("test1", {"a": 1, "b": [2, 4]}, update=True)
        assert ok
        # List
        store.match("test2", "hello")
        assert len(store.list_snapshots()) == 2
        # Delete
        store.delete("test2")
        assert len(store.list_snapshots()) == 1
        # assert_snapshot
        assert_snapshot(store, "test1", {"a": 1, "b": [2, 4]})
        try:
            assert_snapshot(store, "test1", {"a": 999})
            assert False
        except AssertionError:
            pass
    finally:
        if os.path.exists(path): os.unlink(path)
    print("  snapshot2: ALL TESTS PASSED")
