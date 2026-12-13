"""A fictional equipment report with a typo, a draft marker and repeated text."""

from report_edits import Edit, EditError, Section, replay, verify


def main() -> None:
    source = (
        Section("header", "[draft] Dome inspextion"),
        Section("status", "East gate closed. West gate closed."),
    )
    edits = (
        Edit("header", "inspextion", "inspection"),
        Edit("header", "[draft] ", ""),
    )
    submitted = (
        Section("header", "Dome inspection"),
        Section("status", "East gate closed. West gate closed."),
    )
    verify(source, edits, submitted)
    print(f"PASS  {source[0].text} -> {submitted[0].text}")

    for invalid in (
        [Edit("status", "closed", "open")],
        [Edit("header", "Dome inspextion", "Check"), edits[0]],
    ):
        try:
            replay(source, invalid)
        except EditError as error:
            print(f"HOLD  {error}")
        else:
            raise RuntimeError("An invalid edit was accepted")

    # A small extra change can look plausible while falling outside the edit log.
    changed = (submitted[0], Section("status", "East gate open. West gate closed."))
    try:
        verify(source, edits, changed)
    except EditError as error:
        print(f"HOLD  {error}")
    else:
        raise RuntimeError("An unrecorded change was accepted")


if __name__ == "__main__":
    main()
