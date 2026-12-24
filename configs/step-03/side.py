from geo import *
S={k:Sheet(k) for k in("prize","abf2","A","B")}; Q={}
for k,s in S.items(): y,x=s.pts(20); Q[k]=(s.at(y,x),s.at(y,x,"n")); print(k,"centre",Q[k][0].mean(0).round(0),"mean normal",Q[k][1].mean(0).round(2))
T={k:cKDTree(q[0]) for k,q in Q.items()}
for a,b in(("A","B"),("A","prize"),("B","prize")):
    d,i=T[b].query(Q[a][0]); m=d<30; c=(Q[a][1][m]*Q[b][1][i[m]]).sum(1); print(a,b,"near points",m.sum(),"cos between normals median",np.median(c).round(2),"same direction share",(c>0).mean().round(2))
c=np.array([7726/2,7726/2])
for k,(p,n) in Q.items(): r=p[:,:2]-c; r/=np.linalg.norm(r,axis=1,keepdims=True); print(k,"normal pointing outward from scan centre, share",((n[:,:2]*r).sum(1)>0).mean().round(2))
