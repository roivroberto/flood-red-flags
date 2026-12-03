from flood.field_audit import FIELDS


def test_no_predictor_is_unknown_at_award_except_flagged_uncertain():
    for name, (known, used, _) in FIELDS.items():
        if used == "yes":
            assert known in ("yes", "uncertain"), name


def test_status_and_progress_are_excluded():
    for name in ("status", "progress", "amountPaid", "completionDate"):
        assert FIELDS[name][1] == "no"
