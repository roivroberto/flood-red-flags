from flood.extract.schema import Row, quote_in_source, squash, validate

SRC = "The COA found “no structure” at the site in Pandi.\nIt was P92.6 million."


def test_squash_handles_curly_quotes_and_nbsp():
    assert squash("“no structure” at the site in Pandi") in squash(SRC)


def test_quote_must_be_present():
    assert quote_in_source("found no structure", SRC) is False
    assert quote_in_source("It was P92.6 million.", SRC)


def test_validate_drops_bad_rows():
    good = Row("s", "A", "It was P92.6 million.", "ghost", "COA")
    bad_quote = Row("s", "B", "invented sentence", "ghost", "COA")
    bad_enum = Row("s", "C", "It was P92.6 million.", "fraud", "COA")
    kept, dropped = validate([good, bad_quote, bad_enum], SRC)
    assert kept == [good] and len(dropped) == 2
