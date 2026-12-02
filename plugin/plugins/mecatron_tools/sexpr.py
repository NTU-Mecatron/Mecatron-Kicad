"""Minimal KiCad s-expression reader/writer helpers (stdlib only)."""
import re

_TOK = re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))')


def parse(text):
    """Parse text into nested lists. Quoted strings keep their content; atoms stay str."""
    stack, cur = [], []
    pos = 0
    n = len(text)
    while pos < n:
        m = _TOK.match(text, pos)
        if not m:
            break
        pos = m.end()
        if m.group(1):
            stack.append(cur)
            cur = []
        elif m.group(2):
            done = cur
            cur = stack.pop()
            cur.append(done)
        elif m.group(3) is not None:
            cur.append(m.group(3).replace('\\"', '"').replace("\\\\", "\\"))
        else:
            cur.append(m.group(4))
    return cur[0] if len(cur) == 1 else cur


def find_all(node, name):
    """Yield every sub-list whose head is `name`, searching recursively."""
    if isinstance(node, list):
        if node and node[0] == name:
            yield node
        for c in node:
            yield from find_all(c, name)


def child(node, name):
    for c in node:
        if isinstance(c, list) and c and c[0] == name:
            return c
    return None


def q(s):
    """Quote a string for output."""
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'
