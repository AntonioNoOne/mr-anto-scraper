import importlib.util
from pathlib import Path

_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_fix_class.py"
_spec = importlib.util.spec_from_file_location("check_fix_class", _SCRIPT)
check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check)


def test_a_fix_without_the_class_line_is_stopped():
    assert check.missing_class("fix(chat): ask instead of stopping\n\nbody\n")
    assert check.missing_class("fix: one prompt\n")


def test_a_fix_that_names_its_class_passes():
    assert not check.missing_class(
        "fix(agent): one clarify contract\n\nClasse: every prompt that offers tools; all three covered.\n"
    )
    assert not check.missing_class("fix: x\n\nClass: unique, only caller of this parser\n")


def test_other_commit_types_and_git_comments_are_left_alone():
    assert not check.missing_class("feat(ui): new panel\n")
    assert not check.missing_class("docs: typo\n")
    assert check.missing_class(
        "# Please enter the commit message\nfix: y\n# Classe: in a comment does not count\n"
    )


def test_an_empty_class_line_does_not_count():
    assert check.missing_class("fix: z\n\nClasse:\n")


def test_main_reads_the_message_file(tmp_path):
    msg = tmp_path / "COMMIT_EDITMSG"
    msg.write_text("fix: z\n", encoding="utf-8")
    assert check.main(["--commit-msg", str(msg)]) == 1
    msg.write_text("fix: z\n\nClasse: unique\n", encoding="utf-8")
    assert check.main(["--commit-msg", str(msg)]) == 0
