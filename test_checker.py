from checker import check, SUPPORTED, PARTIAL, UNSUPPORTED

def load(name):
    with open(f"cases/{name}.txt") as f:
        return f.read()

REF = load("refund_policy")

def verdicts(answer_name):
    return [r["verdict"] for r in check(REF, load(answer_name))]

def test_supported():
    assert verdicts("answer_supported") == [SUPPORTED, SUPPORTED, SUPPORTED]

def test_unsupported():
    assert verdicts("answer_unsupported") == [UNSUPPORTED, UNSUPPORTED]

def test_mixed():
    # The answer gets the refund window right, gives the wrong turnaround, and adds a coupon.
    assert verdicts("answer_mixed") == [SUPPORTED, PARTIAL, UNSUPPORTED]
