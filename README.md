# Grounded Checker

Give Grounded Checker a source document and an AI answer. It checks each sentence in the answer against the source and returns the results as JSON. Everything runs locally with Python's standard library.

## Set up and run

1. Open a terminal in the folder containing `checker.py`, `test_checker.py`, and `cases/`. In PowerShell, use `Set-Location "C:\path\to\project"` with your project path.
2. Run `python --version` to check that Python 3 is available. If your installation uses `py -3` on Windows or `python3` on macOS or Linux, use that command in place of `python` throughout this guide.
3. Run `python checker.py` to start. Enter the reference first and the answer second. You only need to install a package if you plan to run the automated tests.

## Try the refund examples

All three answers are checked against `cases/refund_policy.txt`. Run any of these commands from the project folder.

```sh
python checker.py --reference cases/refund_policy.txt --answer cases/answer_supported.txt
python checker.py --reference cases/refund_policy.txt --answer cases/answer_unsupported.txt
python checker.py --reference cases/refund_policy.txt --answer cases/answer_mixed.txt
```

| Answer file | Verdicts in order | What the answer says |
| --- | --- | --- |
| `answer_supported.txt` | `supported`, `supported`, `supported` | It gives the policy's refund window, receipt requirement, and processing time. |
| `answer_unsupported.txt` | `unsupported`, `unsupported` | It promises instant refunds and a free coupon. |
| `answer_mixed.txt` | `supported`, `partial`, `unsupported` | It gets the refund window right, changes the processing time, and adds a coupon. |

## Work with your own reference and answer

### Enter text in the terminal

Use the interactive prompts when each text fits on one line.

```sh
python checker.py
```

1. Paste or type the source at **Reference Document** and press Enter.
2. Paste or type the response at **AI Answer** and press Enter.
3. Read the results in the JSON array after the second prompt.

A line can contain several sentences. If your source or answer contains line breaks, save it as a text file and use the commands below.

Try this pair, pressing Enter after each line.

```text
Refunds are processed within 5 to 7 business days.
Refunds are processed within 3 business days.
```

The answer has the same content words as the reference, so it scores `1.0`. The different processing time gives it a `partial` verdict.

```json
[
  {
    "claim": "Refunds are processed within 3 business days.",
    "score": 1.0,
    "verdict": "partial",
    "evidence": "Refunds are processed within 5 to 7 business days."
  }
]
```

### Read from text files

Save the source as `my_reference.txt` and the answer as `my_answer.txt` in the project folder. Then run this command.

```sh
python checker.py --reference my_reference.txt --answer my_answer.txt
```

Both flags take paths to plain-text files. Absolute paths work too. If a path contains spaces, quote it, as in `--reference "my files/reference document.txt"`. You can also check a custom answer against `cases/refund_policy.txt`.

## Run the tests

Install `pytest` with the Python interpreter you use for the checker.

```sh
python -m pip install pytest
```

Run this from the project folder to check all three bundled answers against their expected verdicts. If they all match, pytest reports `3 passed`.

```sh
python -m pytest -q
```

To test only the mixed answer, pass the test name after `test_checker.py::`.

```sh
python -m pytest -q test_checker.py::test_mixed
```

### View the JSON for all bundled answers

In PowerShell, run this loop to print each answer filename and the corresponding JSON array.

```powershell
foreach ($case in Get-ChildItem -Path cases/answer_*.txt) {
    Write-Output $case.Name
    python checker.py --reference cases/refund_policy.txt --answer $case.FullName
}
```

## Understand the JSON

| Field | Meaning |
| --- | --- |
| `claim` | The sentence from the answer. The results use the same order as the answer. |
| `score` | The share of the claim's unique content words that appear in the best match. The displayed value is rounded to two decimal places. |
| `verdict` | Using the unrounded score, `supported` starts at `0.9`, `partial` covers `0.6` up to `0.9`, and `unsupported` covers scores below `0.6`. The number check can lower a `supported` verdict. |
| `evidence` | The best-matching source sentence for scores of `0.6` or higher. Lower scores give `null`. |

After scoring, the checker compares number tokens such as `3` and `7` against those in the matching sentence. If the match lacks even one of the claim's numbers, a `supported` verdict becomes `partial` while the overlap score stays the same. A blank answer returns an empty array, `[]`.

Append `> results.json` to save the JSON to a file. The prompts stay visible because the checker sends them to standard error.

## How the score is calculated

1. Split the reference and answer into sentences using `.`, `?`, or `!` followed by whitespace. Treat each answer sentence as a claim.
2. Lowercase the words and discard common ones such as `the` and `is`. Strip a final `s` from words longer than three letters and count each resulting word once.
3. Score each source sentence against the claim. Keep the first sentence that reaches the highest positive overlap score.
4. Assign the verdict from the score, check the claim's numbers, and emit the result.

Check the evidence before relying on a verdict. A paraphrase like `needed` in place of `required` can lower the score. A claim can also score highly when it drops a word that changes the meaning, such as `not` in `not eligible`.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `python` is unrecognized or opens the Microsoft Store | Check that Python 3 is installed and available on your PATH. On Windows, try `py -3 --version`. |
| `can't open file 'checker.py'` | Change to the folder containing `checker.py` and rerun the command. |
| `FileNotFoundError` | Check the spelling and extension. Resolve relative paths from your current folder and quote any path that contains a space. |
| `the following arguments are required` | Pass both file paths, or leave both flags out to use the prompts. |
| `No module named pytest` | Install pytest with `python -m pip install pytest` using the interpreter that runs the tests. |
