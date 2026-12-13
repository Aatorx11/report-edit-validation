# Report edit validation

An editor fixes a typo in a report heading. The submitted copy also changes the status of a gate from “closed” to “open.” Can the edit log explain every change?

This small Python library checks the submitted text against the original report and the proposed edits. It flags ambiguous instructions, overlapping replacements and changes that nobody recorded.

## Try it

Run these commands from the repository root with Python 3.10 or newer. The demo uses the standard library and runs offline.

```sh
python demo.py
python -m unittest -v
```

The [demo](demo.py) runs four independent checks on a fictional observatory inspection.

```text
PASS  [draft] Dome inspextion -> Dome inspection
HOLD  Edit 1: ambiguous source phrase
HOLD  Overlapping edits in one section
HOLD  Recorded report differs from replay
```

The report says `East gate closed. West gate closed.` Replacing `closed` would leave the program guessing which gate to update. A reviewer can resolve the conflict by specifying the full phrase `East gate closed`.

## Design

[The validator](report_edits.py) treats each edit as a section name, an exact source phrase and a replacement. It resolves all phrases against the original text before it builds the result. This keeps one replacement from silently becoming the target of the next edit.

| Check | Behavior |
| --- | --- |
| Source phrase | Require exactly one match in the named section. Even `aa` in `aaa` has two possible matches. |
| Edit boundaries | Sort the affected ranges and reject overlaps. Adjacent edits are safe. |
| Replay | Assemble the revised sections from unchanged slices and replacements. Preserve whitespace and line endings. |
| Verification | Compare the reconstructed report with the submitted copy, including section names and order. |

The [tests](test_report_edits.py) also show a limit of this approach. A logged change from “closed” to “open” can pass even if the gate never moved. A reviewer still needs to decide whether the change is correct.

## Scope

This is a standalone, AI-assisted reimplementation of the edit checks from a medical report processing workflow. All example text was written for this demo. The original reports, research code, model prompts and review data stay outside this repository. The library checks consistency only. It makes no clinical judgments.
