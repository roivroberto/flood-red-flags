from flood.holdout import HOLDOUT, load_holdout


def test_holdout_groups_and_exclusions():
    groups, excluded = load_holdout(HOLDOUT)
    assert sorted(groups) == ["H1", "H2", "H3", "H4", "H5"]
    assert set(excluded) == {"H6", "H7"}


def test_holdout_has_no_overlap_with_original_labels():
    from flood.labels import load_labels
    from flood.evaluate import LABELS

    taken = set(load_labels(LABELS)["contract_id"])
    ids = {c for g in load_holdout(HOLDOUT)[0].values() for c in g}
    assert ids and not (ids & taken)
