from lessonsplice.cli import main


def test_doctor():
    assert main(["doctor"]) == 0
