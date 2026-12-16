import os
import threading


line_lock = threading.Lock()


def run_line(parts, folder):
    with line_lock:
        previous = os.getcwd()
        os.chdir(folder)
        try:
            return os.system(' '.join(parts))
        finally:
            os.chdir(previous)
