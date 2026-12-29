import json,datetime as dt
D=json.load(open('golden-entries.json'));P=dt.datetime.fromisoformat
F=sorted(([P(f[0]),P(f[1])]+f[2:] for f in D['feeds']),key=lambda f:f[0])
pu=[[P(x[0]),P(x[1])]+x[2:] for x in D['p']];di=[[P(x[0]),x[1]] for x in D['d']]
prev=None
for f in F:
    g=0 if prev is None else (f[0]-prev).total_seconds()/60
    f+= [g, 1 if prev is None or g>30 else 0]; prev=f[0]
def stat(a,b):
    f=[x for x in F if a<=x[0]<b];br=[x for x in f if x[2]=='Breast'];bo=[x for x in f if x[2]=='Bottle'];p=[x for x in pu if a<=x[0]<b];d=[x[1] for x in di if a<=x[0]<b]
    s=lambda i,l:sum(x[i] for x in l)
    L,R=s(3,br),s(4,br)
    bw=sum(1 for x in bo if not any(abs((q[0]-x[0]).total_seconds())<=3600 for q in pu+[z for z in F if z[2]=='Breast']))
    return dict(B=sum(x[8] for x in f),C=L+R,D=s(5,bo),E=sum(x!='Dirty' for x in d),F=sum(x!='Wet' for x in d),G=s(3,p)+s(4,p),H=round(max(x[7] for x in f)/60,2),I=len(br),J=len(bo),K=L,L=R,M=sum(x[5] for x in bo if x[6]=='Breast milk'),N=sum(x[5] for x in bo if x[6]=='Formula'),O=len(p),P=s(3,p),Q=s(4,p),R=bw)
days=[dt.datetime(2026,12,d) for d in range(24,30)]
o=dt.timedelta(1);S=[stat(d,d+o) for d in days]
for d,s in list(zip(days,S))[::-1]: print(d.day,list(s.values()))
print('avg',[round(sum(s[k] for s in S[1:5])/4,3) for k in S[0]])
n=dt.datetime(2026,12,29,15,59,3);print('24h',list(stat(n-o,n).values()))
