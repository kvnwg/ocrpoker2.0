from ocrbench.metrics import vote_rows


def _r(cl, field, pred, gt, accepted=True):
    return {"cluster": cl, "field": field, "kind": "amount", "scored": True, "gt": gt, "pred": pred,
            "accepted": accepted}


def test_vote_majority_abstain_and_silent():
    rows = [_r("t:0", "pot", "12", "12")] * 3 + [_r("t:0", "pot", "17", "12")] * 2      # 3/5 wins
    rows += [_r("t:0", "a", "5", "5"), _r("t:0", "a", "6", "5")]                          # 1/2 < 0.6: abstain
    rows += [_r("t:1", "b", "9", "8")] * 4 + [_r("t:1", "b", "", "8", accepted=False)]   # wrong but agreed
    v = {x["field"]: x for x in vote_rows(rows, 0.6)}
    assert v["pot"]["pred"] == "12" and v["pot"]["exact"]
    assert v["a"]["abstain"] and not v["a"]["silent_wrong"]
    assert v["b"]["silent_wrong"] and v["b"]["n_frames"] == 5
