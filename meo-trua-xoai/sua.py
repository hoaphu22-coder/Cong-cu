import cv2,numpy as np,os,shutil,subprocess
R=lambda n:cv2.imread(f'f/{n:03d}.png').astype(np.float32)
H,W=1344,768; k=1/.684
# trái xoài cắt từ khung 164
im=cv2.imread('f/164.png'); m=np.full((H,W),cv2.GC_BGD,np.uint8); c=(int(300+82*k),int(499*k))
cv2.circle(m,(c[0],c[1]+6),118,cv2.GC_PR_BGD,-1); cv2.circle(m,c,45,cv2.GC_FGD,-1)
cv2.ellipse(m,c,(86,70),-35,0,360,cv2.GC_PR_FGD,-1); cv2.circle(m,c,40,cv2.GC_FGD,-1)
cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
a=((m==1)|(m==3)).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(a); a=(l==l[c[1],c[0]]).astype(np.uint8)
a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((7,7),np.uint8)); h=cv2.convexHull(max(cv2.findContours(a,0,2)[0],key=cv2.contourArea)); a[:]=0; e=cv2.fitEllipse(h); cv2.fillPoly(a,[h],1); print(e); A=cv2.GaussianBlur(a.astype(np.float32),(0,0),1.2)
print('xoài',c,cv2.boundingRect(a)); X=im.astype(np.float32)
im=cv2.imread('f/056.png'); m=np.full((H,W),cv2.GC_BGD,np.uint8); c0=(372,364)
cv2.ellipse(m,c0,(178,222),0,0,360,cv2.GC_PR_BGD,-1); m[:160]=0; cv2.ellipse(m,c0,(150,195),0,0,360,cv2.GC_PR_FGD,-1); cv2.ellipse(m,(370,350),(115,155),0,0,360,cv2.GC_FGD,-1); m[:160]=0
cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK)
a=((m==1)|(m==3)).astype(np.uint8); a=cv2.morphologyEx(a,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(41,41))); a=cv2.erode(a,np.ones((5,5),np.uint8)); A=cv2.GaussianBlur(a.astype(np.float32),(0,0),2); X=im.astype(np.float32); print('xoài mới',cv2.boundingRect(a))
def dat(g,dy,rot,dx=0):
    M=cv2.getRotationMatrix2D(c0,rot,.4); M[0,2]+=c[0]-c0[0]+dx; M[1,2]+=c[1]-c0[1]+dy
    return cv2.warpAffine(A,M,(W,H),flags=cv2.INTER_AREA),cv2.warpAffine(X*A[...,None],M,(W,H),flags=cv2.INTER_AREA)
plate=np.median(np.stack([R(n) for n in range(178,206,3)]),0).astype(np.float32)
D={162:[(150,100),(202,0)],163:[(137,124),(200,0)],164:[(130,150),(200,0)],165:[(117,185),(200,0)],166:[(107,215),(168,82),(198,0)],167:[(102,248),(168,82),(198,0)],168:[(88,285),(165,90),(192,0)],169:[(83,312),(167,90),(192,0)],170:[(70,337),(168,90),(192,0)],171:[(65,352),(98,285),(127,215),(148,145),(158,100),(165,60)],172:[(58,360),(95,285),(127,215),(148,145),(157,110),(163,75)],173:[(60,360),(95,280),(130,220),(145,180)],174:[(60,360),(80,305),(110,260),(125,230)],175:[(56,364),(66,340),(80,310),(105,265)],176:[(56,364),(66,340),(80,310)]}
shutil.rmtree('g',ignore_errors=True); os.makedirs('g'); T0,T1=154,163; o=0
for n in range(1,231):
    if 55<=n<=70 or 145<=n<=148: continue
    g=R(n)
    if n in D:
        z=np.zeros((H,W),np.uint8); p=np.array([[300+x*k,y*k] for x,y in D[n]],np.float32); p[0]+=(p[1]-p[0])/np.linalg.norm(p[1]-p[0])*4
        cv2.polylines(z,[np.int32(p)],False,255,25); z=cv2.GaussianBlur(z.astype(np.float32)/255,(0,0),2)[...,None]; g=g*(1-z)+plate*z
    if T0<=n<=T1:
        al=np.zeros((H,W),np.float32); co=np.zeros((H,W,3),np.float32); N=10 if n<T1 else 1
        for i in range(N):
            u=min(1,(n+(i/N-.5)*.25-T0)/(T1-T0)) if N>1 else 1; q,w=dat(g,-850*(1-max(0,u)**1.7),-55*u,-40*(1-u)); al+=q/N; co+=w/N
        if n==T1: # che vệt nhòe bằng bụng sạch ở khung 162
            z=np.zeros((H,W),np.float32); cv2.circle(z,c,125,1,-1); z=cv2.GaussianBlur(z,(0,0),8)[...,None]; g=g*(1-z)+R(164)*z
        if n<T1: g=g*(1-al[...,None])+co
    o+=1; cv2.imwrite(f'g/{o:03d}.png',np.clip(g,0,255).astype(np.uint8))
print('khung',o)

v=np.full((H,W,3),255.,np.float32); cv2.imwrite('x.png',(v*(1-A[...,None])+X*A[...,None])[620:840,320:520])
