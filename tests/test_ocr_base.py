from ocrbench.ocr import levenshtein, normalize


def test_levenshtein():
    assert levenshtein("kitten", "sitting") == 3 and levenshtein("", "abc") == 3 and levenshtein("a", "a") == 0


def test_normalize():
    assert normalize("amount", " 12,45O.5 ") == "12,45,5"
    assert normalize("amount", "1 234,567") == "1234,567"
    assert normalize("rank", "io") == "10"
    assert normalize("name", "Cedar !") == "Cedar"
