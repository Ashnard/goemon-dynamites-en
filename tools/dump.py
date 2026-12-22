"""Dump the Japanese script to text/script_jp.txt in the tag format build.py reads."""
import sys, os; sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from script import *
CT = {0:'{end}',1:'{clr}',2:'{noskip}',3:'{wait}',4:'{hold}',5:'{blink<}',6:'{blink>}',7:'\n',8:'',9:'{skipok}',10:'{dA}',11:'{dB}',12:'{c0C}',13:'{c0D}',14:'{nl1}',15:'{pause}'}
def tag(op, ar, b, lab):
    L = lambda a: '#%d' % lab[b, a][0]
    if op == 'ch': return ar[0]
    if op == 'ctl': return CT[ar[0]]
    if op == 'num': return '{num%02x}' % ar[0]
    if op == 'rep': return ar[1] * ar[0]
    if op == 'sp': return '　' * ar[0]
    if op == 'msg': return '{=%d}' % ar[0]
    if op == 'choose': return '{choose}'
    if op in ('ifset', 'ifclr'): return '{%s %04x %s}' % (op, ar[0], L(ar[1]))
    if op == 'if': return '{if %02x %04x %s %s}' % (ar[0], ar[1], '-' if ar[2] is None else '%x' % ar[2], L(ar[3]))
    if op == 'goto': return '{goto %s}' % L(ar[0])
    if op == 'var': return '{var %02x %04x %s}' % (ar[0], ar[1], '-' if ar[2] is None else '%x' % ar[2])
    if op in ('setf', 'clrf', 'xorf'): return '{%s %04x}' % (op, ar[0])
    return '{%s %s}' % (op, ' '.join('%02x' % x for x in ar))
def render():
    ins, lab = walk(); out = {}
    for i, (b, a) in enumerate(msgs()):
        s = ''; ch = False
        while True:
            l, op, ar = ins[b, a]
            if op == 'ref': s += ''.join(tag(o, x, b, lab) for o, x in expand(b, ar[1], ar[0]))
            else: s += tag(op, ar, b, lab)
            a += l
            if op == 'choice': ch = True
            if op == 'choose' or (op == 'goto' and not ch) or (op == 'ctl' and ar[0] == 0): break
            if (b, a) in lab: s += '{fall #%d}' % lab[b, a][0]; break
        out[i] = s
    return out
if __name__ == '__main__':
    R = render()
    with open(os.path.join(ROOT, 'text/script_jp.txt'), 'w', encoding='utf8', newline='\n') as f:
        for i, s in R.items(): f.write('@%d\n%s\n' % (i, s))
    print(len(R), sum(len(s) for s in R.values()))
