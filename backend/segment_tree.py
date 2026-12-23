"""Dynamic range-add / point-query segment tree for a month's minute slots."""
class Node:
    __slots__=("left","right","ids")
    def __init__(self): self.left=self.right=None; self.ids=set()

class SegmentTree:
    def __init__(self, size):
        self.size=max(1,size); self.root=Node()
    def add(self, ql, qr, campaign_id):
        # Add id to half-open slot range [ql, qr).
        def rec(node,l,r):
            if ql<=l and r<=qr:
                node.ids.add(campaign_id); return
            mid=(l+r)//2
            if ql<mid:
                if not node.left: node.left=Node()
                rec(node.left,l,mid)
            if qr>mid:
                if not node.right: node.right=Node()
                rec(node.right,mid,r)
        if ql<qr: rec(self.root,0,self.size)
    def remove(self, ql, qr, campaign_id):
        def rec(node,l,r):
            if ql<=l and r<=qr:
                node.ids.discard(campaign_id); return
            mid=(l+r)//2
            if ql<mid and node.left: rec(node.left,l,mid)
            if qr>mid and node.right: rec(node.right,mid,r)
        if ql<qr: rec(self.root,0,self.size)
    def query(self, point):
        if not 0<=point<self.size: return set()
        node=self.root; l=0; r=self.size; result=set()
        while node:
            result |= node.ids
            if r-l<=1: break
            mid=(l+r)//2
            if point<mid: node=node.left; r=mid
            else: node=node.right; l=mid
        return result
