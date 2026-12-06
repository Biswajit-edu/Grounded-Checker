"""Compare each sentence in an AI answer with a reference document.

Usage:
    python checker.py
    python checker.py --reference cases/refund_policy.txt --answer cases/answer_mixed.txt
"""
import argparse
import json
import re
import sys

SUPPORTED, PARTIAL, UNSUPPORTED = "SUPPORTED", "PARTIAL", "UNSUPPORTED"

STOPWORDS = set(
    "a an the is are was were be been to of for in on at by and or but if as it its "
    "this that these those you your we our they their with from will can may also "
    "do does did have has had so than then there here".split()
)
# Minimum share of the claim's content words in a single reference sentence.
SUPPORTED_MIN = 0.9
PARTIAL_MIN = 0.6


def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def words(sentence):
    """Return distinct content words after filtering and normalization."""
    out = set()
    for w in re.findall(r"[a-z]+", sentence.lower()):
        if w in STOPWORDS:
            continue
        if len(w) > 3 and w.endswith("s"):
            w = w[:-1]
        out.add(w)
    return out


def numbers(sentence):
    return set(re.findall(r"\d+(?:\.\d+)?", sentence))


def check(reference, answer):
    """Score answer sentences against the reference and return results in order."""
    ref_sentences = split_sentences(reference)
    results = []
    for claim in split_sentences(answer):
        claim_words = words(claim)
        best, best_score = None, 0.0
        for ref in ref_sentences:
            score = len(claim_words & words(ref)) / len(claim_words) if claim_words else 0.0
            if score > best_score:
                best, best_score = ref, score

        if best_score >= SUPPORTED_MIN:
            verdict = SUPPORTED
        elif best_score >= PARTIAL_MIN:
            verdict = PARTIAL
        else:
            verdict = UNSUPPORTED

        # Check numbers separately so a high word score can still yield PARTIAL.
        bad_numbers = numbers(claim) - numbers(best or "")
        if bad_numbers and verdict == SUPPORTED:
            verdict = PARTIAL

        results.append({
            "claim": claim,
            "verdict": verdict,
            "score": round(best_score, 2),
            "evidence": best if best_score >= PARTIAL_MIN else None,
            "unmatched_numbers": sorted(bad_numbers),
        })
    return results


def main():
    if len(sys.argv) == 1:
        print("Reference Document: ", end="", file=sys.stderr, flush=True)
        ref = input()
        print("AI Answer: ", end="", file=sys.stderr, flush=True)
        ans = input()
    else:
        ap = argparse.ArgumentParser(description="Check which parts of an answer a reference supports.")
        ap.add_argument("--reference", required=True)
        ap.add_argument("--answer", required=True)
        args = ap.parse_args()
        with open(args.reference) as f:
            ref = f.read()
        with open(args.answer) as f:
            ans = f.read()

    output = [
        {
            "claim": result["claim"],
            "score": result["score"],
            "verdict": result["verdict"].lower(),
            "evidence": result["evidence"],
        }
        for result in check(ref, ans)
    ]
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
