"""Attach the controlling terminal in a fresh process before running lazygit."""

import os
import sys

if __name__ == "__main__":
    _, terminal, repository = sys.argv
    os.login_tty(int(terminal))
    os.execlp("lazygit", "lazygit", "-p", repository)
