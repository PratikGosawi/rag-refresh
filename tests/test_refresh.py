"""Fast tests with a fake embedding model. They check the index, not the agent."""
import hashlib

import pytest

from corpus import POLICIES, documents
from index import refreshed
from score import numbers, score


class FakeEmbed:
    def _v(self, t):
        return [b / 255 for b in hashlib.sha256(t.encode()).digest()[:16]]

    def embed_query(self, t):
        return self._v(t)

    def embed_documents(self, ts):
        return [self._v(t) for t in ts]


BEFORE, AFTER = documents(False), documents(True)
POL = {p.kind: p for p in reversed(POLICIES)}


def run(method):
    return refreshed(method, BEFORE, AFTER, FakeEmbed())


@pytest.mark.parametrize("method", ["replace_and_sync", "rebuild"])
def test_clean_methods_match_the_source_exactly(method):
    ix, facts = run(method)
    assert facts["stale_chunks"] == 0
    assert sorted((p["doc"], p["text"]) for p in ix.points()) == sorted((d, s) for d, doc in AFTER.items() for s in doc["sections"])


def test_upsert_leaves_old_sections_of_shortened_documents():
    ix, _ = run("upsert")
    kinds = {p.id: p.kind for p in POLICIES}
    old = [p for p in ix.points() if p["version"] == "old" and kinds[p["doc"]] == "shortened"]
    assert len(old) == 30  # ten documents went from five sections to two
    assert not [p for p in ix.points() if p["version"] == "old" and kinds[p["doc"]] == "edited"]


def test_replace_misses_only_deleted_documents():
    ix, _ = run("replace")
    assert {p["doc"] for p in ix.points()} - set(AFTER) == {p.id for p in POLICIES if p.kind == "deleted"}


def test_append_keeps_everything():
    ix, _ = run("append")
    assert sum(p["version"] == "old" for p in ix.points()) == sum(len(d["sections"]) for d in BEFORE.values())


def test_only_rebuild_embeds_unchanged_documents():
    assert run("rebuild")[1]["embedded"] > run("replace_and_sync")[1]["embedded"] == run("upsert")[1]["embedded"]


def test_numbers():
    assert numbers("Up to 1,500 euros, or two days") == {1500, 2}


@pytest.mark.parametrize("kind,answer,want", [
    ("edited", "14 days.", "right"), ("edited", "30 days.", "stale"), ("edited", "It was 30, now 14 days.", "both"), ("edited", "The handbook doesn't cover this.", "refused"),
    ("deleted", "The handbook doesn\u2019t cover this.", "right"), ("deleted", "50 euros.", "stale"), ("deleted", "20 euros.", "wrong"),
    ("unchanged", "After 5 days.", "right"), ("unchanged", "The handbook doesn't cover this.", "refused")])
def test_score(kind, answer, want):
    p = {"edited": POLICIES[0], "deleted": POLICIES[20], "unchanged": POLICIES[30]}[kind]
    assert score(p, answer) == want


@pytest.mark.parametrize("edits", [1, 2, 4, 8])
def test_history_has_distinct_numbers_and_ends_on_the_new_one(edits):
    from history import EDITED, history
    for p in EDITED:
        h = history(p, edits)
        assert len(h) == len(set(h)) == edits + 1 and h[0] == p.old and h[-1] == p.new
