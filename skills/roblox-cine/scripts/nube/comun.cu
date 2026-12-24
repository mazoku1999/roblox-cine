#include "gl.h"
#ifdef __CUDACC__
#define KER extern "C" __global__
#else
#define KER static
#endif
using g::vec4;
// un triángulo ya en pantalla: coordenadas en 1/256 de píxel
struct Esq{int x[3],y[3];float z[3];float off;int bx0,by0,bx1,by1;u32 dib,tri,ini,nt;};
struct Sal{void* zb;int W;int modo;Quad* q;u32* nq;u32 maxq;};
D bool arma(Esq& e,const vec4* p,const Dib& d,const Rg& R){
 for(int i=0;i<3;i++){float iw=1.f/p[i].w;e.x[i]=(int)lrintf(((p[i].x*iw)*.5f+.5f)*R.vw*256.f)+R.vx*256;e.y[i]=(int)lrintf(((p[i].y*iw)*.5f+.5f)*R.vh*256.f)+R.vy*256;e.z[i]=p[i].z*iw*.5f+.5f;}
 i64 ar=(i64)(e.x[1]-e.x[0])*(e.y[2]-e.y[0])-(i64)(e.x[2]-e.x[0])*(e.y[1]-e.y[0]);if(ar==0)return false;bool fr=(ar>0)==((d.fl&4u)!=0u);u32 cu=d.fl&3u;if((cu==1&&!fr)||(cu==2&&fr))return false;
 if(ar<0){int t=e.x[1];e.x[1]=e.x[2];e.x[2]=t;t=e.y[1];e.y[1]=e.y[2];e.y[2]=t;float f=e.z[1];e.z[1]=e.z[2];e.z[2]=f;ar=-ar;}
 int mx=g::min(g::min(e.x[0],e.x[1]),e.x[2]),Mx=g::max(g::max(e.x[0],e.x[1]),e.x[2]),my=g::min(g::min(e.y[0],e.y[1]),e.y[2]),My=g::max(g::max(e.y[0],e.y[1]),e.y[2]);
 e.bx0=g::max(R.x0,(mx+127)>>8);e.bx1=g::min(R.x1-1,(Mx-128)>>8);e.by0=g::max(R.y0,(my+127)>>8);e.by1=g::min(R.y1-1,(My-128)>>8);if(e.bx0>e.bx1||e.by0>e.by1)return false;
 e.off=0;if(d.fl&4096u){float ia=256.f/(float)ar;float d1=e.z[1]-e.z[0],d2=e.z[2]-e.z[0];float zx=(d1*(e.y[2]-e.y[0])-d2*(e.y[1]-e.y[0]))*ia,zy=(d2*(e.x[1]-e.x[0])-d1*(e.x[2]-e.x[0]))*ia;e.off=fmaxf(fabsf(zx),fabsf(zy))*d.pf+d.pu*(1.f/16777216.f);}return true;}
D void suelta(const Esq& e,int x0,int y0,int x1,int y1,const Sal& s,u32 fl,u32 prog){
 i64 dx0=e.x[2]-e.x[1],dy0=e.y[2]-e.y[1],dx1=e.x[0]-e.x[2],dy1=e.y[0]-e.y[2],dx2=e.x[1]-e.x[0],dy2=e.y[1]-e.y[0];
 if(s.modo==2){x0&=~1;y0&=~1;} i64 X=(i64)x0*256+128,Y=(i64)y0*256+128;i64 E0=dx0*(Y-e.y[1])-dy0*(X-e.x[1]),E1=dx1*(Y-e.y[2])-dy1*(X-e.x[2]),E2=dx2*(Y-e.y[0])-dy2*(X-e.x[0]);float ia=1.f/(float)(E0+E1+E2);float d1=(e.z[1]-e.z[0])*ia,d2=(e.z[2]-e.z[0])*ia;
 int b0=(dy0<0||(dy0==0&&dx0<0))?0:-1,b1=(dy1<0||(dy1==0&&dx1<0))?0:-1,b2=(dy2<0||(dy2==0&&dx2<0))?0:-1;dx0*=256;dx1*=256;dx2*=256;dy0*=256;dy1*=256;dy2*=256;
 // descarta el bloque si queda entero fuera de un lado
 {i64 w=x1-x0+1,h=y1-y0+1;if(E0+(dy0<0?-dy0*w:0)+(dx0>0?dx0*h:0)<0||E1+(dy1<0?-dy1*w:0)+(dx1>0?dx1*h:0)<0||E2+(dy2<0?-dy2*w:0)+(dx2>0?dx2*h:0)<0)return;}
 if(s.modo!=2){for(int y=y0;y<=y1;y++){i64 a=E0,b=E1,c=E2;size_t f=(size_t)y*s.W;for(int x=x0;x<=x1;x++){if(((a+b0)|(b+b1)|(c+b2))>=0){float z=e.z[0]+(float)b*d1+(float)c*d2+e.off;if(z>=0.f&&z<=1.f){u32 q=z24(z);
    if(s.modo==0){u32* p=(u32*)s.zb+f+x;if(q<*(volatile u32*)p)atomicMin(p,q);}else{u64 v=((u64)q<<40)|(0xFFFFFFFFFFull-(((u64)e.dib<<24)|e.tri));u64* p=(u64*)s.zb+f+x;if(v<*(volatile u64*)p)atomicMin(p,v);}}}a-=dy0;b-=dy1;c-=dy2;}E0+=dx0;E1+=dx1;E2+=dx2;}return;}
 for(int y=y0;y<=y1;y+=2){i64 A=E0,B=E1,C=E2;for(int x=x0;x<=x1;x+=2){u32 m=0;u32 zz[4]={0,0,0,0};for(int k=0;k<4;k++){int px=x+(k&1),py=y+(k>>1);if(px<e.bx0||px>e.bx1||py<e.by0||py>e.by1)continue;i64 a=A-dy0*(k&1)+dx0*(k>>1),b=B-dy1*(k&1)+dx1*(k>>1),c=C-dy2*(k&1)+dx2*(k>>1);if(((a+b0)|(b+b1)|(c+b2))<0)continue;float z=e.z[0]+(float)b*d1+(float)c*d2+e.off;if(z<0.f||z>1.f)continue;u32 q=z24(z);
    if(fl&8u){size_t i=(size_t)py*s.W+px;u32 o=(fl&(1u<<31))?((const u32*)s.zb)[i]:(u32)(((const u64*)s.zb)[i]>>40);if(q>o)continue;}m|=1u<<k;zz[k]=q;}
   if(m){u32 i=atomicAdd(s.nq,1u);if(i<s.maxq){Quad& q=s.q[i];q.q=(u32)(x>>1)|((u32)(y>>1)<<16);q.md=e.dib|(m<<16);q.tri=e.tri;q.prog=prog;for(int k=0;k<4;k++)q.z[k]=zz[k];}}
   A-=2*dy0;B-=2*dy1;C-=2*dy2;}E0+=2*dx0;E1+=2*dx1;E2+=2*dx2;}}
D void emite(const vec4* p,u32 k,u32 tri,const Dib& d,const Rg& R,const Sal& s,Esq* gr,u64* cnt,u32 maxg,int chico){Esq e;if(!arma(e,p,d,R))return;e.dib=k;e.tri=tri;int w=e.bx1-e.bx0+1,h=e.by1-e.by0+1;if((i64)w*h<=chico){suelta(e,e.bx0,e.by0,e.bx1,e.by1,s,d.fl,d.prog);return;}
 u32 nt=((e.bx1>>5)-(e.bx0>>5)+1)*((e.by1>>5)-(e.by0>>5)+1);u64 o=atomicAdd(cnt,(1ull<<40)|nt);u32 i=(u32)(o>>40);if(i<maxg){e.ini=(u32)(o&0xFFFFFFFFFFull);e.nt=nt;gr[i]=e;}}
KER void k_tri(u32 n,const u32* pre,const u32* dl,u32 nd,const Dib* dibs,const vec4* clip,Rg R,Sal s,Esq* gr,u64* cnt,u32 maxg,int chico){
 u32 t=blockIdx.x*blockDim.x+threadIdx.x;if(t>=n)return;u32 j=busca(pre,nd,t),k=dl[j];const Dib& d=dibs[k];u32 tri=t-pre[j];u32 v[3];vertices(d,tri,v);vec4 p[10];for(int i=0;i<3;i++)p[i]=clip[d.clip+v[i]];
 #define F3(c) ((c(p[0]))&&(c(p[1]))&&(c(p[2])))
 #define A1(a) (a.x>a.w)
 #define A2(a) (a.x<-a.w)
 #define A3(a) (a.y>a.w)
 #define A4(a) (a.y<-a.w)
 #define A5(a) (a.z<-a.w)
 #define A6(a) (a.z>a.w)
 if(F3(A1)||F3(A2)||F3(A3)||F3(A4)||F3(A5)||F3(A6))return;
 const float G=8.f,WE=1e-5f;bool ok=true;for(int i=0;i<3;i++){vec4 a=p[i];if(!(a.z>=-a.w&&a.w>WE&&fabsf(a.x)<=G*a.w&&fabsf(a.y)<=G*a.w))ok=false;}
 if(ok){emite(p,k,tri,d,R,s,gr,cnt,maxg,chico);return;}
 vec4 o[10];int m=3;for(int c=0;c<6&&m>=3;c++){int r=0;for(int i=0;i<m;i++){vec4 a=p[i],b=p[(i+1)%m];float da,db;
   #define DIS(a) (c==0?a.w-WE:c==1?a.z+a.w:c==2?G*a.w-a.x:c==3?G*a.w+a.x:c==4?G*a.w-a.y:G*a.w+a.y)
   da=DIS(a);db=DIS(b);if(da>=0)o[r++]=a;if((da>=0)!=(db>=0)){float f=da/(da-db);o[r++]=a+(b-a)*f;}}m=r;for(int i=0;i<m;i++)p[i]=o[i];}
 for(int i=1;i+1<m;i++){vec4 q[3]={p[0],p[i],p[i+1]};emite(q,k,tri,d,R,s,gr,cnt,maxg,chico);}}
KER void k_tes(u32 n,const Esq* gr,u32 ng,const Dib* dibs,Sal s){u32 t=blockIdx.x*blockDim.x+threadIdx.x;if(t>=n)return;u32 a=0,b=ng;while(b-a>1){u32 m=(a+b)>>1;if(gr[m].ini<=t)a=m;else b=m;}Esq e=gr[a];u32 l=t-e.ini;if(l>=e.nt)return;int tw=(e.bx1>>5)-(e.bx0>>5)+1;int tx=(e.bx0>>5)+l%tw,ty=(e.by0>>5)+l/tw;const Dib& d=dibs[e.dib];suelta(e,g::max(e.bx0,tx<<5),g::max(e.by0,ty<<5),g::min(e.bx1,(tx<<5)+31),g::min(e.by1,(ty<<5)+31),s,d.fl,d.prog);}
// reparte los cuadritos visibles entre los programas
KER void k_cla(const u64* vis,Rg R,const Dib* dibs,u32* hist,u32* cur,Quad* out){int qx0=R.x0>>1,qy0=R.y0>>1,qw=((R.x1-1)>>1)-qx0+1,qh=((R.y1-1)>>1)-qy0+1;int t=blockIdx.x*blockDim.x+threadIdx.x;if(t>=qw*qh)return;int x=(qx0+t%qw)*2,y=(qy0+t/qw)*2;u64 id[4];for(int k=0;k<4;k++){int px=x+(k&1),py=y+(k>>1);id[k]=0;if(px<R.x0||px>=R.x1||py<R.y0||py>=R.y1)continue;u64 v=vis[(size_t)py*R.W+px]&0xFFFFFFFFFFull;if(v!=0xFFFFFFFFFFull)id[k]=(0xFFFFFFFFFFull-v)+1;}
 for(int k=0;k<4;k++){if(!id[k])continue;u32 m=1u<<k;for(int j=k+1;j<4;j++)if(id[j]==id[k]){m|=1u<<j;id[j]=0;}u64 v=id[k]-1;u32 dd=(u32)(v>>24),p=dibs[dd].prog;if(!out)atomicAdd(hist+p,1u);else{Quad& q=out[atomicAdd(cur+p,1u)];q.q=(u32)(x>>1)|((u32)(y>>1)<<16);q.md=dd|(m<<16);q.tri=(u32)(v&0xFFFFFFu);q.prog=p;}}}
KER void k_par(u32 n,const Quad* in,u32* hist,u32* cur,Quad* out){u32 t=blockIdx.x*blockDim.x+threadIdx.x;if(t>=n)return;const Quad& q=in[t];if(!out)atomicAdd(hist+q.prog,1u);else out[atomicAdd(cur+q.prog,1u)]=q;}
// mezcla los fragmentos transparentes en el orden en que se dibujaron
KER void k_mez(Rg R,u32* cab,const Frag* fr,const Dib* dibs,u64* vis,void* dst,int fmt){int w=R.x1-R.x0,h=R.y1-R.y0,t=blockIdx.x*blockDim.x+threadIdx.x;if(t>=w*h)return;size_t i=(size_t)(R.y0+t/w)*R.W+R.x0+t%w;u32 f=cab[i];if(f==0xFFFFFFFFu)return;cab[i]=0xFFFFFFFFu;const int M=48;u32 L[M];u64 K[M];int n=0;
 for(;f!=0xFFFFFFFFu;f=fr[f].sig){u64 k=((u64)fr[f].dib<<32)|fr[f].tri;if(n==M){if(k<K[0])continue;for(int j=1;j<M;j++){K[j-1]=K[j];L[j-1]=L[j];}n--;}int j=n++;while(j>0&&K[j-1]>k){K[j]=K[j-1];L[j]=L[j-1];j--;}K[j]=k;L[j]=f;}
 u32 z=vis?(u32)(vis[i]>>40):0xFFFFFFu,z0=z;vec4 c=lee_px(dst,fmt,i);for(int j=0;j<n;j++){const Frag& q=fr[L[j]];u32 fl=dibs[q.dib].fl;if((fl&8u)&&q.z>z)continue;if((fl&24u)==24u)z=q.z;c=mezcla(vec4(q.c[0],q.c[1],q.c[2],q.c[3]),c,(fl>>8)&15);}
 pon_px(dst,fmt,i,c);if(vis&&z!=z0)vis[i]=((u64)z<<40)|0xFFFFFFFFFFull;}
KER void k_nor(size_t n,u64* v){size_t t=(size_t)blockIdx.x*blockDim.x+threadIdx.x;if(t<n)v[t]|=0xFFFFFFFFFFull;}
KER void k_lim(Rg R,void* p,int tipo,vec4 c){int w=R.x1-R.x0,h=R.y1-R.y0,t=blockIdx.x*blockDim.x+threadIdx.x;if(t>=w*h)return;size_t i=(size_t)(R.y0+t/w)*R.W+R.x0+t%w;if(tipo==5)((u32*)p)[i]=z24(c.x);else if(tipo==6)((u64*)p)[i]=((u64)z24(c.x)<<40)|0xFFFFFFFFFFull;else pon_px(p,tipo,i,c);}
KER void k_mip(const Tex* T,int l){const Tex& t=*T;int w=g::max(1,t.w>>l),h=g::max(1,t.h>>l),W=g::max(1,t.w>>(l-1)),H=g::max(1,t.h>>(l-1));int k=blockIdx.x*blockDim.x+threadIdx.x;if(k>=w*h)return;int x=k%w,y=k/w;vec4 s(0.f);for(int j=0;j<2;j++)for(int i=0;i<2;i++)s+=g::texel(t,t.off[l-1],W,g::min(2*x+i,W-1),g::min(2*y+j,H-1));pon_px((void*)t.p,t.fmt,(size_t)t.off[l]+k,s*.25f);}
