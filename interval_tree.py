"""Treap-based interval search tree augmented with subtree max_end."""
import random

class Node:
    __slots__ = ("item", "key", "priority", "left", "right", "max_end")
    def __init__(self, item):
        self.item = item
        self.key = (item["start"], item["id"])
        self.priority = random.random()
        self.left = self.right = None
        self.max_end = item["end"]

def mx(n):
    return n.max_end if n else ""

def update(n):
    if n:
        n.max_end = max(n.item["end"], mx(n.left), mx(n.right))
    return n

def rotate_right(y):
    x=y.left; y.left=x.right; x.right=y
    update(y); return update(x)

def rotate_left(x):
    y=x.right; x.right=y.left; y.left=x
    update(x); return update(y)

class IntervalTree:
    def __init__(self): self.root=None
    def insert(self, item):
        def rec(n):
            if not n: return Node(item)
            key=(item["start"],item["id"])
            if key < n.key:
                n.left=rec(n.left)
                if n.left.priority < n.priority: n=rotate_right(n)
            else:
                n.right=rec(n.right)
                if n.right.priority < n.priority: n=rotate_left(n)
            return update(n)
        self.root=rec(self.root)
    def remove(self, item):
        key=(item["start"],item["id"])
        def rec(n):
            if not n: return None
            if key < n.key: n.left=rec(n.left)
            elif key > n.key: n.right=rec(n.right)
            else:
                if not n.left: return n.right
                if not n.right: return n.left
                if n.left.priority < n.right.priority:
                    n=rotate_right(n); n.right=rec(n.right)
                else:
                    n=rotate_left(n); n.left=rec(n.left)
            return update(n)
        self.root=rec(self.root)
    def overlaps(self, start, end):
        found=[]
        def visit(n):
            if not n or n.max_end <= start: return
            if n.left and n.left.max_end > start: visit(n.left)
            # Half-open overlap: a.start < end and start < a.end
            if n.item["start"] < end and start < n.item["end"]:
                found.append(n.item)
            if n.item["start"] < end: visit(n.right)
        visit(self.root)
        return sorted(found,key=lambda x:(x["start"],x["id"]))
