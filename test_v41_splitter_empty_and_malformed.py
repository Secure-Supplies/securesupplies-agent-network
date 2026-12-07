from v27_stream_splitter import split_v27_streams


def test_split_v27_streams_handles_empty_and_malformed_inputs():
    empty_out = split_v27_streams([], [])
    assert empty_out == {
        "public_stream": [],
        "internal_review_stream": [],
        "excluded_candidates": [],
    }

    malformed_out = split_v27_streams(
        signals=[None, "not-a-dict", 123],
        candidates=[None, "not-a-dict", {"qualification_status": "new_unverified"}],
    )
    assert malformed_out["public_stream"] == []
    assert malformed_out["internal_review_stream"] == []
    assert len(malformed_out["excluded_candidates"]) == 3
    assert malformed_out["excluded_candidates"][0]["reason"] == "malformed_candidate_record"
    assert malformed_out["excluded_candidates"][1]["reason"] == "malformed_candidate_record"
    assert malformed_out["excluded_candidates"][2]["reason"] == "status_not_under_review"
