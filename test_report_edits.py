import unittest
from itertools import permutations

from report_edits import Edit, EditError, Section, replay, verify


class ReplayTests(unittest.TestCase):
    def test_reordering_edits_cannot_change_output(self):
        source = (Section("line", "Red blue green"),)
        edits = [
            Edit("line", "Red", "blue"),
            Edit("line", "blue ", ""),
            Edit("line", "green", "violet"),
        ]
        for sequence in permutations(edits):
            with self.subTest(sequence=sequence):
                self.assertEqual(replay(source, sequence), (Section("line", "blue violet"),))

    def test_same_phrase_in_another_section_is_untouched(self):
        source = (Section("east", "closed"), Section("west", "closed"))
        result = replay(source, [Edit("west", "closed", "open")])
        self.assertEqual(result, (Section("east", "closed"), Section("west", "open")))

    def test_adjacent_edits_preserve_unicode_and_line_endings(self):
        source = [Section("line", "Δ\tAB\r\n")]
        edits = [Edit("line", "A", "αβ"), Edit("line", "B", "")]
        self.assertEqual(replay(source, edits), (Section("line", "Δ\tαβ\r\n"),))

    def test_ambiguous_phrases_including_overlapping_matches(self):
        for text, phrase in [("x x", "x"), ("aaa", "aa")]:
            with self.subTest(text=text), self.assertRaisesRegex(EditError, "ambiguous"):
                replay([Section("s", text)], [Edit("s", phrase, "y")])

    def test_intersecting_nested_or_duplicate_spans_are_rejected(self):
        for pair in [("abc", "cd"), ("abcd", "bc"), ("ab", "ab")]:
            with self.subTest(pair=pair), self.assertRaisesRegex(EditError, "Overlapping"):
                replay([Section("s", "abcd")], [Edit("s", term, "") for term in pair])

    def test_edits_cannot_target_text_added_by_another_edit(self):
        edits = [Edit("line", "one", "two"), Edit("line", "two", "three")]
        with self.assertRaisesRegex(EditError, "missing"):
            replay([Section("line", "one")], edits)

    def test_invalid_sources(self):
        for source in [[], [Section(" ", "x")], [Section("s", "x"), Section("s", "y")]]:
            with self.subTest(source=source), self.assertRaises(EditError):
                replay(source, [])

    def test_unknown_sections_empty_targets_and_no_ops(self):
        for edit in [Edit("other", "a", "b"), Edit("s", "", "b"), Edit("s", "a", "a")]:
            with self.subTest(edit=edit), self.assertRaises(EditError):
                replay([Section("s", "a")], [edit])

    def test_failure_leaves_input_intact_and_error_does_not_echo_text(self):
        source = [Section("one", "A"), Section("two", "B")]
        edits = [Edit("one", "A", "X"), Edit("two", "private-phrase", "Y")]
        with self.assertRaises(EditError) as issue:
            replay(source, edits)
        self.assertEqual(source, [Section("one", "A"), Section("two", "B")])
        self.assertNotIn("private-phrase", str(issue.exception))

    def test_exact_verification_includes_structure_and_whitespace(self):
        source = (Section("one", "First"), Section("two", "Second"))
        edits = [Edit("one", "First", "1")]
        expected = (Section("one", "1"), Section("two", "Second"))
        verify(source, edits, expected)
        for submitted in [
            expected[::-1],
            (Section("wrong", "1"), expected[1]),
            (expected[0], Section("two", "Second ")),
            (expected[0], Section("two", "Changed")),
            (expected[0],),
        ]:
            with self.subTest(submitted=submitted), self.assertRaisesRegex(EditError, "differs"):
                verify(source, edits, submitted)

    def test_a_logged_but_inaccurate_edit_can_replay(self):
        # A reviewer still needs to decide whether the gate really opened.
        verify([Section("gate", "closed")], [Edit("gate", "closed", "open")],
               [Section("gate", "open")])


if __name__ == "__main__":
    unittest.main()
