"""Test file for TK1 check.
TK1 check detects file handles which are left open.

Regression for #13. Each handle is opened in alternative branches
and closed after the branches. Neither handle should trigger TK1.

Includes PK5 check, which detects file openings without exception
handling.
"""


def TK1(argument):
    try:
        if argument:
            f = open("test.txt", "w")
        else:
            f = open("test.txt", "a")
        f.write("qwerty\n")
        f.close()
    except OSError:
        pass

    try:
        f2 = open("test.txt", "r")
        f2.read()
    except Exception:
        try:
            f2 = open("test.txt", "w")
            f2.write("qwerty\n")
        except OSError:
            pass
    f2.close()

    return None
# TK1()
