// --- etapas de un programa
#ifdef __CUDACC__
#define KER extern "C" __global__
#else
#define KER static
#endif
KER void k_vs(u32 n,const u32* pre,const u32* dl,u32 nd,const Dib* dibs,const float* U,const Tex* T,g::vec4* clip,float* var){
 u32 t=blockIdx.x*blockDim.x+threadIdx.x;if(t>=n)return;u32 k=busca(pre,nd,t);const Dib& d=dibs[dl[k]];u32 l=t-pre[k],ins=l/d.vcnt,vid=d.vmin+l-ins*d.vcnt;
 VS s;s._mata=false;s.gl_VertexID=(int)vid;s.carga(U+d.uni,T);lee_atr(s,d,vid,ins);s.main_();clip[d.clip+l]=s.gl_Position;pon_var(s,var+d.var+(size_t)l*NVAR);}
D g::vec3 bari(g::vec4 a,g::vec4 b,g::vec4 c,float X,float Y,float& z,float& iw){float ax=a.x-X*a.w,ay=a.y-Y*a.w,bx=b.x-X*b.w,by=b.y-Y*b.w,cx=c.x-X*c.w,cy=c.y-Y*c.w;float e0=bx*cy-by*cx,e1=cx*ay-cy*ax,e2=ax*by-ay*bx;float s=e0+e1+e2;s=s!=0.f?1.f/s:0.f;e0*=s;e1*=s;e2*=s;float w=e0*a.w+e1*b.w+e2*c.w;iw=w!=0.f?1.f/w:0.f;z=(e0*a.z+e1*b.z+e2*c.z)*iw;return g::vec3(e0,e1,e2);}
// modo 0: escribe directo; 1: guarda fragmentos para mezclar en orden; 2: solo profundidad (sombras con recorte)
KER void k_fs(u32 n,const Quad* qs,const Dib* dibs,const g::vec4* clip,const float* var,const float* U,const Tex* T,Rg R,void* dst,int fmt,int modo,u32* cab,Frag* fr,u32 fb){
 u32 t=blockIdx.x*blockDim.x+threadIdx.x;if((t>>2)>=n)return;u32 l=t&3u;const Quad& q=qs[t>>2];const Dib& d=dibs[q.md&0xFFFFu];int px=(int)(q.q&0xFFFFu)*2+(int)(l&1u),py=(int)(q.q>>16)*2+(int)(l>>1);
 u32 v[3];vertices(d,q.tri,v);g::vec4 a=clip[d.clip+v[0]],b=clip[d.clip+v[1]],c=clip[d.clip+v[2]];float z,iw;g::vec3 k=bari(a,b,c,(px+.5f-R.vx)/R.vw*2.f-1.f,(py+.5f-R.vy)/R.vh*2.f-1.f,z,iw);
 FS s;s._mata=false;s.gl_FragCoord=g::vec4(px+.5f,py+.5f,z*.5f+.5f,iw);float ar=a.x*(b.y*c.w-c.y*b.w)-b.x*(a.y*c.w-c.y*a.w)+c.x*(a.y*b.w-b.y*a.w);s.gl_FrontFacing=(ar>0.f)==((d.fl&4u)!=0u);s.carga(U+d.uni,T);
 lee_var(s,var+d.var+(size_t)v[0]*NVAR,var+d.var+(size_t)v[1]*NVAR,var+d.var+(size_t)v[2]*NVAR,k);s._sal()=g::vec4(0,0,0,1);s.main_();
 if(!((q.md>>(16+l))&1u)||s._mata)return;size_t i=(size_t)py*R.W+px;
 if(modo==0)pon_px(dst,fmt,i,s._sal());else if(modo==2)atomicMin((u32*)dst+i,q.z[l]);else{u32 id=fb+t;Frag& f=fr[id];g::vec4 o=s._sal();f.c[0]=o.x;f.c[1]=o.y;f.c[2]=o.z;f.c[3]=o.w;f.z=q.z[l];f.dib=q.md&0xFFFFu;f.tri=q.tri;f.sig=atomicExch(cab+i,id);}}
#ifdef LLENO
KER void k_lleno(const Dib* d,const float* U,const Tex* T,Rg R,void* dst,int fmt,int mz){int t=blockIdx.x*blockDim.x+threadIdx.x;int w=R.x1-R.x0,h=R.y1-R.y0;if(t>=w*h)return;int px=R.x0+t%w,py=R.y0+t/w;FS s;s._mata=false;s.gl_FragCoord=g::vec4(px+.5f,py+.5f,.5f,1.f);s.gl_FrontFacing=true;s.carga(U+d->uni,T);s.v=g::vec2((px+.5f-R.vx)/R.vw,(py+.5f-R.vy)/R.vh);s._sal()=g::vec4(0,0,0,1);s.main_();size_t i=(size_t)py*R.W+px;pon_px(dst,fmt,i,mz?mezcla(s._sal(),lee_px(dst,fmt,i),mz):s._sal());}
#endif
