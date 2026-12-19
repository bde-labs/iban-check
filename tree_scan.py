"""Check the project tree without writing files."""
import os
import sys


def scan(root, listdir=os.listdir, islink=os.path.islink, isdir=os.path.isdir,
         isfile=os.path.isfile, opener=open):
    def visit(path, name, root_child=False):
        if islink(path):
            return False
        if root_child and name == ".git" and (isdir(path) or isfile(path)):
            return True
        if name == "__pycache__" or name.endswith(".pyc"):
            return False
        if isdir(path):
            return all(visit(os.path.join(path, child), child) for child in listdir(path))
        if not isfile(path):
            return False
        with opener(path, "rb") as stream:
            data = stream.read()
        if bytes([0]) in data:
            return False
        try:
            data.decode("utf-8")
        except UnicodeDecodeError:
            return False
        return True

    try:
        return all(visit(os.path.join(root, name), name, True) for name in listdir(root))
    except OSError:
        return False


if __name__ == "__main__":
    if not scan("."):
        print("project tree scan failed", file=sys.stderr)
        raise SystemExit(1)
