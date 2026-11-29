import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,r"C:\Users\User\AppData\Local\Temp\claude\5224c2694f8db20e\c0ab98cf-06e0-450a-ae38-d53de3344abd\scratchpad\rhine")
from load import *
import statistics as st
W=load('KAUB','W'); Q=load('KAUB','Q')
pairs={}
for t,w in W.items():
    q=Q.get(t)
    if q is not None: pairs.setdefault(int(w),[]).append(q)
print('Kaub rating (W cm -> distinct Q values seen in 31 days)')
for w in sorted(pairs):
    if 95<=w<=200 and (w%5==0 or 110<=w<=120):
        print(w, sorted(set(pairs[w])), len(pairs[w]))
# worms rating
W2=load('WORMS','W'); Q2=load('WORMS','Q')
p2={}
for t,w in W2.items():
    q=Q2.get(t)
    if q is not None: p2.setdefault(int(w),[]).append(q)
print('Worms rating')
for w in sorted(p2):
    if w%10==0 or 90<=w<=130 and w%5==0: print(w, sorted(set(p2[w])))
W3=load('MAXAU','W'); Q3=load('MAXAU','Q')
p3={}
for t,w in W3.items():
    q=Q3.get(t)
    if q is not None: p3.setdefault(int(w),[]).append(q)
print('Maxau rating')
for w in sorted(p3):
    if w%10==0: print(w, sorted(set(p3[w])))
