# 10 bài MẪU viết mới để công khai. Không thuộc các bộ kín dùng để chọn model.
# T: (id, đề, [(biểu thức, kết quả đúng)], lời giải mẫu)
T = []
def add(i, p, c, r): T.append((i, p, c, r))

add("m01_merge", "Implement `merge(intervals: list[tuple[int,int,str]], gap: int) -> list[tuple[int,int,list[str]]]`. Intervals are inclusive (start, end, label). Merge two intervals when next.start - current.end <= gap. Return merged intervals sorted by start, each with the sorted list of distinct labels. Input may be unsorted and may contain nested intervals.",
[("merge([], 0)", []), ("merge([(5,9,'b'),(1,3,'a')], 1)", [(1,3,['a']),(5,9,['b'])]), ("merge([(5,9,'b'),(1,3,'a')], 2)", [(1,9,['a','b'])]),
 ("merge([(1,10,'x'),(2,3,'y'),(11,12,'x')], 1)", [(1,12,['x','y'])]), ("merge([(1,1,'a'),(1,1,'a')], 0)", [(1,1,['a'])])],
"""def merge(v, gap):
    out=[]
    for s,e,l in sorted(v):
        if out and s-out[-1][1]<=gap: out[-1][1]=max(out[-1][1],e); out[-1][2].add(l)
        else: out.append([s,e,{l}])
    return [(s,e,sorted(l)) for s,e,l in out]""")

add("m02_duration", "Implement `parse_duration(s: str) -> int | None` returning seconds. Format: one or more <integer><unit> parts with units d, h, m, s, in strictly decreasing order of size, each unit at most once, no spaces, no sign, ASCII digits only. Return None for any invalid input.",
[("parse_duration('1h30m')", 5400), ("parse_duration('2d5s')", 172805), ("parse_duration('90m')", 5400), ("parse_duration('30m1h')", None), ("parse_duration('1h1h')", None),
 ("parse_duration('')", None), ("parse_duration('1h ')", None), ("parse_duration('-1s')", None), ("parse_duration('١s')", None), ("parse_duration('1h\\n')", None)],
"""import re
def parse_duration(s):
    m=re.fullmatch(r'(?:([0-9]+)d)?(?:([0-9]+)h)?(?:([0-9]+)m)?(?:([0-9]+)s)?',s)
    if not s or not m: return None
    return sum(int(g or 0)*k for g,k in zip(m.groups(),(86400,3600,60,1)))""")

add("m03_ttl_lru", "Implement `run(capacity: int, ops: list[tuple]) -> list`. An LRU cache with expiry. Ops: ('put', t, key, value, ttl) and ('get', t, key); t is a non-decreasing integer time. An entry is expired when t >= put_time + ttl. put of an existing key replaces value and expiry and makes it most recent. Before evicting on a put of a new key, drop all expired entries; if still full evict the least recently used. A successful get makes the key most recent. Return the list of results of all get ops (None if missing). capacity >= 1.",
[("run(1,[('put',0,'a',1,10),('get',1,'a'),('put',2,'b',2,10),('get',3,'a'),('get',3,'b')])", [1,None,2]),
 ("run(2,[('put',0,'a',1,100),('put',0,'b',2,1),('put',5,'c',3,100),('get',5,'a'),('get',5,'b'),('get',5,'c')])", [1,None,3]),
 ("run(2,[('put',0,'a',1,100),('put',0,'b',2,100),('get',1,'a'),('put',2,'c',3,100),('get',3,'b'),('get',3,'a')])", [1,None,1]),
 ("run(2,[('put',0,'a',1,3),('get',3,'a')])", [None]),
 ("run(2,[('put',0,'a',1,100),('put',0,'b',2,100),('put',1,'a',9,100),('put',2,'c',3,100),('get',3,'a'),('get',3,'b')])", [9,None])],
"""def run(cap, ops):
    d={}; out=[]
    for op in ops:
        t=op[1]; k=op[2]
        if op[0]=='put':
            if k in d: del d[k]
            else:
                for x in [x for x,(v,e) in d.items() if t>=e]: del d[x]
                if len(d)>=cap: del d[next(iter(d))]
            d[k]=(op[3],t+op[4])
        else:
            if k in d and t<d[k][1]: d[k]=d.pop(k); out.append(d[k][0])
            else: out.append(None)
    return out""")

add("m04_split", "Implement `split(total: int, weights: list[int]) -> list[int]`: split a non-negative integer amount proportionally to non-negative weights using the largest remainder method, using exact integer arithmetic only. Ties go to the lower index. A zero weight always gets 0. If all weights are zero or the list is empty, raise ValueError. The result must sum to total.",
[("split(10,[1,1,1])", [4,3,3]), ("split(0,[5,5])", [0,0]), ("split(100,[0,1,2])", [0,33,67]), ("split(7,[1,0,1])", [4,0,3]),
 ("split(10**18+1,[1,1])", [500000000000000001,500000000000000000]), ("split(5,[3,3,1])", [2,2,1]), ("_err(split,5,[0,0])", "ValueError")],
"""def split(total, w):
    s=sum(w)
    if not s: raise ValueError
    q=[total*x//s for x in w]
    for i in sorted(range(len(w)),key=lambda i:(-(total*w[i]%s),i))[:total-sum(q)]: q[i]+=1
    return q""")

add("m05_topo", "Implement `order(nodes: list[str], edges: list[tuple[str,str]]) -> list[str] | None`. Edge (a,b) means a must come before b. Return the lexicographically smallest topological order, or None if there is a cycle. Duplicate edges are allowed. Nodes that appear only in edges must also be included.",
[("order(['c','b','a'],[])", ['a','b','c']), ("order(['a','b'],[('b','a')])", ['b','a']), ("order([], [('b','c'),('b','c'),('a','c')])", ['a','b','c']),
 ("order(['a'],[('a','a')])", None), ("order([], [('a','b'),('b','c'),('c','a')])", None), ("order(['z'],[('d','a'),('b','c')])", ['b','c','d','a','z'])],
"""import heapq
def order(nodes, edges):
    ns=set(nodes)|{x for e in edges for x in e}; adj={n:set() for n in ns}; deg=dict.fromkeys(ns,0)
    for a,b in edges:
        if b not in adj[a]: adj[a].add(b); deg[b]+=1
    h=[n for n in ns if not deg[n]]; heapq.heapify(h); out=[]
    while h:
        n=heapq.heappop(h); out.append(n)
        for b in adj[n]:
            deg[b]-=1
            if not deg[b]: heapq.heappush(h,b)
    return out if len(out)==len(ns) else None""")

add("m06_roman", "Implement `roman(s: str) -> int | None`: parse a canonical Roman numeral from 1 to 3999 in upper case. Return None for any non-canonical or invalid string.",
[("roman('MCMXCIV')", 1994), ("roman('MMMCMXCIX')", 3999), ("roman('I')", 1), ("roman('IIII')", None), ("roman('VX')", None), ("roman('IC')", None), ("roman('')", None), ("roman('mm')", None), ("roman('MMMM')", None), ("roman('IXIX')", None), ("roman('XL\\n')", None)],
"""import re
def roman(s):
    if not s or not re.fullmatch(r'M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})',s): return None
    v={'I':1,'V':5,'X':10,'L':50,'C':100,'D':500,'M':1000}; t=0
    for i,c in enumerate(s): t+= -v[c] if i+1<len(s) and v[s[i+1]]>v[c] else v[c]
    return t""")

add("m07_csv", "Implement `parse_line(s: str) -> list[str]` for one CSV record without using the csv module. Separator ','. A field may be quoted with double quotes; inside quotes, '\"\"' means one quote and commas are literal. A quote that does not start a field is literal in an unquoted field. After a closing quote only ',' or end of string is allowed, otherwise raise ValueError. An unterminated quoted field raises ValueError. Spaces are preserved. The empty string yields [''].",
[("parse_line('')", ['']), ("parse_line('a,b,')", ['a','b','']), ("parse_line('\"a,b\",c')", ['a,b','c']), ("parse_line('\"say \"\"hi\"\"\"')", ['say "hi"']),
 ("parse_line('a\"b,c')", ['a"b','c']), ("parse_line(' \"a\" ,b')", [' "a" ','b']), ("parse_line('\"\"')", ['']), ("_err(parse_line,'\"a\"b')", "ValueError"), ("_err(parse_line,'\"ab')", "ValueError")],
"""def parse_line(s):
    out=[]; i=0; n=len(s)
    while True:
        if i<n and s[i]=='"':
            i+=1; f=''
            while True:
                if i>=n: raise ValueError
                if s[i]=='"':
                    if i+1<n and s[i+1]=='"': f+='"'; i+=2; continue
                    i+=1; break
                f+=s[i]; i+=1
            if i<n and s[i]!=',': raise ValueError
        else:
            j=s.find(',',i); j=n if j<0 else j; f=s[i:j]; i=j
        out.append(f)
        if i>=n: return out
        i+=1""")

add("m08_workdays", "Implement `add_workdays(start: str, n: int, holidays: list[str]) -> str` with ISO dates. Working days are Monday to Friday, except holidays. For n > 0 return the n-th working day strictly after start; for n < 0 the |n|-th working day strictly before start; for n == 0 return start if it is a working day, else the next working day.",
[("add_workdays('2026-01-02',1,[])", '2026-01-05'), ("add_workdays('2026-01-05',-1,[])", '2026-01-02'), ("add_workdays('2026-01-03',0,[])", '2026-01-05'),
 ("add_workdays('2026-01-05',0,['2026-01-05','2026-01-06'])", '2026-01-07'), ("add_workdays('2025-12-31',2,['2026-01-01'])", '2026-01-05'), ("add_workdays('2026-01-05',0,[])", '2026-01-05'), ("add_workdays('2024-02-28',1,[])", '2024-02-29')],
"""from datetime import date,timedelta
def add_workdays(s,n,h):
    d=date.fromisoformat(s); h=set(h)
    w=lambda d:d.weekday()<5 and d.isoformat() not in h
    if n==0:
        while not w(d): d+=timedelta(1)
    step=timedelta(1 if n>0 else -1); k=abs(n)
    while k:
        d+=step
        if w(d): k-=1
    return d.isoformat()""")

add("m09_calc", "Implement `calc(expr: str) -> int | None` for integer expressions with + - * / parentheses, unary minus (may repeat) and spaces. '/' truncates toward zero. No unary plus. Do not use eval or ast. Return None for syntax errors or division by zero. Integers may be very large.",
[("calc('2+3*4')", 14), ("calc('-7/2')", -3), ("calc('7/-2')", -3), ("calc('--3')", 3), ("calc('(2+3)*-(4-1)')", -15), ("calc('10-4-3')", 3), ("calc('100000000000000000000/3')", 33333333333333333333),
 ("calc('1/0')", None), ("calc('2+')", None), ("calc('(1')", None), ("calc('1 2')", None), ("calc('+1')", None), ("calc('')", None)],
"""import re
def calc(e):
    t=re.findall(r'[0-9]+|\\S',e); i=0
    def peek(): return t[i] if i<len(t) else None
    def take():
        nonlocal i; i+=1; return t[i-1]
    def atom():
        x=peek()
        if x=='-': take(); return -atom()
        if x=='(':
            take(); v=expr()
            if peek()!=')': raise ValueError
            take(); return v
        if x is None or not x.isdigit(): raise ValueError
        return int(take())
    def term():
        v=atom()
        while peek() in ('*','/'):
            o=take(); b=atom()
            if o=='*': v*=b
            else:
                q=abs(v)//abs(b); v=q if (v<0)==(b<0) else -q
        return v
    def expr():
        v=term()
        while peek() in ('+','-'):
            o=take(); b=term(); v=v+b if o=='+' else v-b
        return v
    try:
        v=expr(); return v if i==len(t) else None
    except (ValueError,ZeroDivisionError): return None""")

add("m10_glob", "Implement `match(pattern: str, path: str) -> bool` for '/'-separated paths. In a segment, '*' matches any run of characters and '?' exactly one character; neither matches '/'. A segment equal to '**' matches zero or more whole segments. All other characters are literal (no character classes, no escapes).",
[("match('a/*/c','a/b/c')", True), ("match('a/*','a/b/c')", False), ("match('a/**/c','a/c')", True), ("match('a/**/c','a/x/y/c')", True), ("match('**','')", True), ("match('**/*.py','x.py')", True),
 ("match('**/*.py','a/b/x.pyc')", False), ("match('a[1]/?','a[1]/z')", True), ("match('a?c','a/c')", False), ("match('a/**','a')", True), ("match('*a*a*a*a*a*a*a*a*a*a*b','a'*60)", False)],
"""import re
from functools import lru_cache
def match(p,s):
    P=p.split('/'); S=s.split('/')
    def seg(a,b):
        i=j=0; star=-1; m=0
        while j<len(b):
            if i<len(a) and a[i]=='*': star=i; m=j; i+=1
            elif i<len(a) and a[i] in ('?',b[j]): i+=1; j+=1
            elif star>=0: m+=1; j=m; i=star+1
            else: return False
        return all(c=='*' for c in a[i:])
    @lru_cache(None)
    def go(i,j):
        if i==len(P): return j==len(S)
        if P[i]=='**': return go(i+1,j) or (j<len(S) and go(i,j+1))
        return j<len(S) and seg(P[i],S[j]) and go(i+1,j+1)
    return go(0,0)""")
