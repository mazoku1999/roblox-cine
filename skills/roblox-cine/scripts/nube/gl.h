#pragma once
typedef unsigned u32; typedef unsigned long long u64; typedef long long i64; typedef unsigned char u8; typedef unsigned short u16;
#define D __device__ __forceinline__
struct At{u64 p;u32 paso,info;};
struct Dib{u64 idx;u32 ity,n,ini,inst,vmin,vcnt,clip,var,uni,prog,fl;float pf,pu;u32 ntri;At a[10];};
struct Tex{const void* p;int w,h,fmt,niv,minl,magl,mipl,ws,wt,aniso,cubo,pad;u32 off[16];};
struct Rg{int x0,y0,x1,y1,vx,vy,vw,vh,W,H;};
struct Quad{u32 q,md,tri,prog,z[4];};
struct Frag{float c[4];u32 z,dib,tri,sig;};
D u32 z24(float z){u32 q=(u32)(z*16777215.f+.5f);return q>16777215u?16777215u:q;}
D float asf(u32 a){union{u32 u;float f;}x;x.u=a;return x.f;} D u32 asu(float a){union{u32 u;float f;}x;x.f=a;return x.u;}
D float h2f(u16 h){u32 o=(h&0x7fffu)<<13;float f=asf(o)*5.192296858534828e33f;if((h&0x7c00u)==0x7c00u)f=65504.f;return asf(asu(f)|((h&0x8000u)<<16));}
D u16 f2h(float v){u32 s=(asu(v)>>16)&0x8000u;float a=fabsf(v);if(!(a<65504.f))a=(a!=a)?0.f:65504.f;u32 b=asu(a*1.925929944387236e-34f);return (u16)(s|((b+0x1000u)>>13));}
namespace g{
struct vec2;struct vec3;struct vec4;struct mat2;struct mat3;struct mat4;
struct bvec2{bool x,y;};struct bvec3{bool x,y,z;};struct bvec4{bool x,y,z,w;};
struct P2{float*a,*b;D void operator=(vec2 v);D void operator+=(vec2 v);D void operator-=(vec2 v);D void operator*=(vec2 v);D void operator*=(float v);D void operator*=(const mat2& m);};
struct P3{float*a,*b,*c;D void operator=(vec3 v);D void operator+=(vec3 v);D void operator*=(vec3 v);D void operator*=(float v);};

struct vec2{float x,y;D vec2(){}D explicit vec2(float a):x(a),y(a){}D vec2(float x_,float y_):x(x_),y(y_){}D explicit vec2(bvec2 b):x(b.x?1.f:0.f),y(b.y?1.f:0.f){}D explicit vec2(vec3 a);D explicit vec2(vec4 a);D float& operator[](int i){return (&x)[i];} D float operator[](int i)const{return (&x)[i];}
 template<int A,int B>D vec2 sw()const;template<int A,int B,int C>D vec3 sw()const;template<int A,int B,int C,int E>D vec4 sw()const;
 template<int I>D vec2& r2(){return *(vec2*)(&x+I);} template<int I>D const vec2& r2()const{return *(const vec2*)(&x+I);} template<int I>D vec3& r3(){return *(vec3*)(&x+I);} template<int I>D const vec3& r3()const{return *(const vec3*)(&x+I);} template<int I>D vec4& r4(){return *(vec4*)(&x+I);} template<int I>D const vec4& r4()const{return *(const vec4*)(&x+I);}
 template<int A,int B>D P2 pw(){P2 p;p.a=&x+A;p.b=&x+B;return p;} template<int A,int B,int C>D P3 pw(){P3 p;p.a=&x+A;p.b=&x+B;p.c=&x+C;return p;}};
struct vec3{float x,y,z;D vec3(){}D explicit vec3(float a):x(a),y(a),z(a){}D vec3(float x_,float y_,float z_):x(x_),y(y_),z(z_){}D explicit vec3(bvec3 b):x(b.x?1.f:0.f),y(b.y?1.f:0.f),z(b.z?1.f:0.f){}D vec3(vec2 a,float b);D vec3(float a,vec2 b);D explicit vec3(vec4 a);D float& operator[](int i){return (&x)[i];} D float operator[](int i)const{return (&x)[i];}
 template<int A,int B>D vec2 sw()const;template<int A,int B,int C>D vec3 sw()const;template<int A,int B,int C,int E>D vec4 sw()const;
 template<int I>D vec2& r2(){return *(vec2*)(&x+I);} template<int I>D const vec2& r2()const{return *(const vec2*)(&x+I);} template<int I>D vec3& r3(){return *(vec3*)(&x+I);} template<int I>D const vec3& r3()const{return *(const vec3*)(&x+I);} template<int I>D vec4& r4(){return *(vec4*)(&x+I);} template<int I>D const vec4& r4()const{return *(const vec4*)(&x+I);}
 template<int A,int B>D P2 pw(){P2 p;p.a=&x+A;p.b=&x+B;return p;} template<int A,int B,int C>D P3 pw(){P3 p;p.a=&x+A;p.b=&x+B;p.c=&x+C;return p;}};
struct vec4{float x,y,z,w;D vec4(){}D explicit vec4(float a):x(a),y(a),z(a),w(a){}D vec4(float x_,float y_,float z_,float w_):x(x_),y(y_),z(z_),w(w_){}D explicit vec4(bvec4 b):x(b.x?1.f:0.f),y(b.y?1.f:0.f),z(b.z?1.f:0.f),w(b.w?1.f:0.f){}D vec4(vec3 a,float b);D vec4(float a,vec3 b);D vec4(vec2 a,vec2 b);D vec4(vec2 a,float b,float c);D vec4(float a,float b,vec2 c);D vec4(float a,vec2 b,float c);D float& operator[](int i){return (&x)[i];} D float operator[](int i)const{return (&x)[i];}
 template<int A,int B>D vec2 sw()const;template<int A,int B,int C>D vec3 sw()const;template<int A,int B,int C,int E>D vec4 sw()const;
 template<int I>D vec2& r2(){return *(vec2*)(&x+I);} template<int I>D const vec2& r2()const{return *(const vec2*)(&x+I);} template<int I>D vec3& r3(){return *(vec3*)(&x+I);} template<int I>D const vec3& r3()const{return *(const vec3*)(&x+I);} template<int I>D vec4& r4(){return *(vec4*)(&x+I);} template<int I>D const vec4& r4()const{return *(const vec4*)(&x+I);}
 template<int A,int B>D P2 pw(){P2 p;p.a=&x+A;p.b=&x+B;return p;} template<int A,int B,int C>D P3 pw(){P3 p;p.a=&x+A;p.b=&x+B;p.c=&x+C;return p;}};
D vec2::vec2(vec3 a):x(a.x),y(a.y){} D vec2::vec2(vec4 a):x(a.x),y(a.y){} D vec3::vec3(vec2 a,float b):x(a.x),y(a.y),z(b){} D vec3::vec3(float a,vec2 b):x(a),y(b.x),z(b.y){} D vec3::vec3(vec4 a):x(a.x),y(a.y),z(a.z){}
D vec4::vec4(vec3 a,float b):x(a.x),y(a.y),z(a.z),w(b){} D vec4::vec4(float a,vec3 b):x(a),y(b.x),z(b.y),w(b.z){} D vec4::vec4(vec2 a,vec2 b):x(a.x),y(a.y),z(b.x),w(b.y){} D vec4::vec4(vec2 a,float b,float c):x(a.x),y(a.y),z(b),w(c){} D vec4::vec4(float a,float b,vec2 c):x(a),y(b),z(c.x),w(c.y){} D vec4::vec4(float a,vec2 b,float c):x(a),y(b.x),z(b.y),w(c){}
template<int A,int B>D vec2 vec2::sw()const{return vec2((&x)[A],(&x)[B]);} template<int A,int B,int C>D vec3 vec2::sw()const{return vec3((&x)[A],(&x)[B],(&x)[C]);} template<int A,int B,int C,int E>D vec4 vec2::sw()const{return vec4((&x)[A],(&x)[B],(&x)[C],(&x)[E]);}
template<int A,int B>D vec2 vec3::sw()const{return vec2((&x)[A],(&x)[B]);} template<int A,int B,int C>D vec3 vec3::sw()const{return vec3((&x)[A],(&x)[B],(&x)[C]);} template<int A,int B,int C,int E>D vec4 vec3::sw()const{return vec4((&x)[A],(&x)[B],(&x)[C],(&x)[E]);}
template<int A,int B>D vec2 vec4::sw()const{return vec2((&x)[A],(&x)[B]);} template<int A,int B,int C>D vec3 vec4::sw()const{return vec3((&x)[A],(&x)[B],(&x)[C]);} template<int A,int B,int C,int E>D vec4 vec4::sw()const{return vec4((&x)[A],(&x)[B],(&x)[C],(&x)[E]);}
D vec2 operator+(vec2 a,vec2 b){return vec2(a.x+b.x,a.y+b.y);} D vec2 operator+(vec2 a,float b){return vec2(a.x+b,a.y+b);} D vec2 operator+(float a,vec2 b){return vec2(a+b.x,a+b.y);} D vec2& operator+=(vec2& a,vec2 b){a.x+=b.x;a.y+=b.y;return a;} D vec2& operator+=(vec2& a,float b){a.x+=b;a.y+=b;return a;}
D vec2 operator-(vec2 a,vec2 b){return vec2(a.x-b.x,a.y-b.y);} D vec2 operator-(vec2 a,float b){return vec2(a.x-b,a.y-b);} D vec2 operator-(float a,vec2 b){return vec2(a-b.x,a-b.y);} D vec2& operator-=(vec2& a,vec2 b){a.x-=b.x;a.y-=b.y;return a;} D vec2& operator-=(vec2& a,float b){a.x-=b;a.y-=b;return a;}
D vec2 operator*(vec2 a,vec2 b){return vec2(a.x*b.x,a.y*b.y);} D vec2 operator*(vec2 a,float b){return vec2(a.x*b,a.y*b);} D vec2 operator*(float a,vec2 b){return vec2(a*b.x,a*b.y);} D vec2& operator*=(vec2& a,vec2 b){a.x*=b.x;a.y*=b.y;return a;} D vec2& operator*=(vec2& a,float b){a.x*=b;a.y*=b;return a;}
D vec2 operator/(vec2 a,vec2 b){return vec2(a.x/b.x,a.y/b.y);} D vec2 operator/(vec2 a,float b){return vec2(a.x/b,a.y/b);} D vec2 operator/(float a,vec2 b){return vec2(a/b.x,a/b.y);} D vec2& operator/=(vec2& a,vec2 b){a.x/=b.x;a.y/=b.y;return a;} D vec2& operator/=(vec2& a,float b){a.x/=b;a.y/=b;return a;}
D vec2 operator-(vec2 a){return vec2(-a.x,-a.y);} D vec2 operator+(vec2 a){return a;} D bool operator==(vec2 a,vec2 b){return a.x==b.x&&a.y==b.y;} D bool operator!=(vec2 a,vec2 b){return !(a==b);}
D bvec2 lessThan(vec2 a,vec2 b){bvec2 r={a.x<b.x,a.y<b.y};return r;}
D bvec2 greaterThan(vec2 a,vec2 b){bvec2 r={a.x>b.x,a.y>b.y};return r;}
D bvec2 lessThanEqual(vec2 a,vec2 b){bvec2 r={a.x<=b.x,a.y<=b.y};return r;}
D bvec2 greaterThanEqual(vec2 a,vec2 b){bvec2 r={a.x>=b.x,a.y>=b.y};return r;}
D bvec2 equal(vec2 a,vec2 b){bvec2 r={a.x==b.x,a.y==b.y};return r;}
D bvec2 notEqual(vec2 a,vec2 b){bvec2 r={a.x!=b.x,a.y!=b.y};return r;}
D bool any(bvec2 a){return a.x||a.y;} D bool all(bvec2 a){return a.x&&a.y;}
D vec3 operator+(vec3 a,vec3 b){return vec3(a.x+b.x,a.y+b.y,a.z+b.z);} D vec3 operator+(vec3 a,float b){return vec3(a.x+b,a.y+b,a.z+b);} D vec3 operator+(float a,vec3 b){return vec3(a+b.x,a+b.y,a+b.z);} D vec3& operator+=(vec3& a,vec3 b){a.x+=b.x;a.y+=b.y;a.z+=b.z;return a;} D vec3& operator+=(vec3& a,float b){a.x+=b;a.y+=b;a.z+=b;return a;}
D vec3 operator-(vec3 a,vec3 b){return vec3(a.x-b.x,a.y-b.y,a.z-b.z);} D vec3 operator-(vec3 a,float b){return vec3(a.x-b,a.y-b,a.z-b);} D vec3 operator-(float a,vec3 b){return vec3(a-b.x,a-b.y,a-b.z);} D vec3& operator-=(vec3& a,vec3 b){a.x-=b.x;a.y-=b.y;a.z-=b.z;return a;} D vec3& operator-=(vec3& a,float b){a.x-=b;a.y-=b;a.z-=b;return a;}
D vec3 operator*(vec3 a,vec3 b){return vec3(a.x*b.x,a.y*b.y,a.z*b.z);} D vec3 operator*(vec3 a,float b){return vec3(a.x*b,a.y*b,a.z*b);} D vec3 operator*(float a,vec3 b){return vec3(a*b.x,a*b.y,a*b.z);} D vec3& operator*=(vec3& a,vec3 b){a.x*=b.x;a.y*=b.y;a.z*=b.z;return a;} D vec3& operator*=(vec3& a,float b){a.x*=b;a.y*=b;a.z*=b;return a;}
D vec3 operator/(vec3 a,vec3 b){return vec3(a.x/b.x,a.y/b.y,a.z/b.z);} D vec3 operator/(vec3 a,float b){return vec3(a.x/b,a.y/b,a.z/b);} D vec3 operator/(float a,vec3 b){return vec3(a/b.x,a/b.y,a/b.z);} D vec3& operator/=(vec3& a,vec3 b){a.x/=b.x;a.y/=b.y;a.z/=b.z;return a;} D vec3& operator/=(vec3& a,float b){a.x/=b;a.y/=b;a.z/=b;return a;}
D vec3 operator-(vec3 a){return vec3(-a.x,-a.y,-a.z);} D vec3 operator+(vec3 a){return a;} D bool operator==(vec3 a,vec3 b){return a.x==b.x&&a.y==b.y&&a.z==b.z;} D bool operator!=(vec3 a,vec3 b){return !(a==b);}
D bvec3 lessThan(vec3 a,vec3 b){bvec3 r={a.x<b.x,a.y<b.y,a.z<b.z};return r;}
D bvec3 greaterThan(vec3 a,vec3 b){bvec3 r={a.x>b.x,a.y>b.y,a.z>b.z};return r;}
D bvec3 lessThanEqual(vec3 a,vec3 b){bvec3 r={a.x<=b.x,a.y<=b.y,a.z<=b.z};return r;}
D bvec3 greaterThanEqual(vec3 a,vec3 b){bvec3 r={a.x>=b.x,a.y>=b.y,a.z>=b.z};return r;}
D bvec3 equal(vec3 a,vec3 b){bvec3 r={a.x==b.x,a.y==b.y,a.z==b.z};return r;}
D bvec3 notEqual(vec3 a,vec3 b){bvec3 r={a.x!=b.x,a.y!=b.y,a.z!=b.z};return r;}
D bool any(bvec3 a){return a.x||a.y||a.z;} D bool all(bvec3 a){return a.x&&a.y&&a.z;}
D vec4 operator+(vec4 a,vec4 b){return vec4(a.x+b.x,a.y+b.y,a.z+b.z,a.w+b.w);} D vec4 operator+(vec4 a,float b){return vec4(a.x+b,a.y+b,a.z+b,a.w+b);} D vec4 operator+(float a,vec4 b){return vec4(a+b.x,a+b.y,a+b.z,a+b.w);} D vec4& operator+=(vec4& a,vec4 b){a.x+=b.x;a.y+=b.y;a.z+=b.z;a.w+=b.w;return a;} D vec4& operator+=(vec4& a,float b){a.x+=b;a.y+=b;a.z+=b;a.w+=b;return a;}
D vec4 operator-(vec4 a,vec4 b){return vec4(a.x-b.x,a.y-b.y,a.z-b.z,a.w-b.w);} D vec4 operator-(vec4 a,float b){return vec4(a.x-b,a.y-b,a.z-b,a.w-b);} D vec4 operator-(float a,vec4 b){return vec4(a-b.x,a-b.y,a-b.z,a-b.w);} D vec4& operator-=(vec4& a,vec4 b){a.x-=b.x;a.y-=b.y;a.z-=b.z;a.w-=b.w;return a;} D vec4& operator-=(vec4& a,float b){a.x-=b;a.y-=b;a.z-=b;a.w-=b;return a;}
D vec4 operator*(vec4 a,vec4 b){return vec4(a.x*b.x,a.y*b.y,a.z*b.z,a.w*b.w);} D vec4 operator*(vec4 a,float b){return vec4(a.x*b,a.y*b,a.z*b,a.w*b);} D vec4 operator*(float a,vec4 b){return vec4(a*b.x,a*b.y,a*b.z,a*b.w);} D vec4& operator*=(vec4& a,vec4 b){a.x*=b.x;a.y*=b.y;a.z*=b.z;a.w*=b.w;return a;} D vec4& operator*=(vec4& a,float b){a.x*=b;a.y*=b;a.z*=b;a.w*=b;return a;}
D vec4 operator/(vec4 a,vec4 b){return vec4(a.x/b.x,a.y/b.y,a.z/b.z,a.w/b.w);} D vec4 operator/(vec4 a,float b){return vec4(a.x/b,a.y/b,a.z/b,a.w/b);} D vec4 operator/(float a,vec4 b){return vec4(a/b.x,a/b.y,a/b.z,a/b.w);} D vec4& operator/=(vec4& a,vec4 b){a.x/=b.x;a.y/=b.y;a.z/=b.z;a.w/=b.w;return a;} D vec4& operator/=(vec4& a,float b){a.x/=b;a.y/=b;a.z/=b;a.w/=b;return a;}
D vec4 operator-(vec4 a){return vec4(-a.x,-a.y,-a.z,-a.w);} D vec4 operator+(vec4 a){return a;} D bool operator==(vec4 a,vec4 b){return a.x==b.x&&a.y==b.y&&a.z==b.z&&a.w==b.w;} D bool operator!=(vec4 a,vec4 b){return !(a==b);}
D bvec4 lessThan(vec4 a,vec4 b){bvec4 r={a.x<b.x,a.y<b.y,a.z<b.z,a.w<b.w};return r;}
D bvec4 greaterThan(vec4 a,vec4 b){bvec4 r={a.x>b.x,a.y>b.y,a.z>b.z,a.w>b.w};return r;}
D bvec4 lessThanEqual(vec4 a,vec4 b){bvec4 r={a.x<=b.x,a.y<=b.y,a.z<=b.z,a.w<=b.w};return r;}
D bvec4 greaterThanEqual(vec4 a,vec4 b){bvec4 r={a.x>=b.x,a.y>=b.y,a.z>=b.z,a.w>=b.w};return r;}
D bvec4 equal(vec4 a,vec4 b){bvec4 r={a.x==b.x,a.y==b.y,a.z==b.z,a.w==b.w};return r;}
D bvec4 notEqual(vec4 a,vec4 b){bvec4 r={a.x!=b.x,a.y!=b.y,a.z!=b.z,a.w!=b.w};return r;}
D bool any(bvec4 a){return a.x||a.y||a.z||a.w;} D bool all(bvec4 a){return a.x&&a.y&&a.z&&a.w;}
D void P2::operator=(vec2 v){*a=v.x;*b=v.y;} D void P2::operator+=(vec2 v){*a+=v.x;*b+=v.y;} D void P2::operator-=(vec2 v){*a-=v.x;*b-=v.y;} D void P2::operator*=(vec2 v){*a*=v.x;*b*=v.y;} D void P2::operator*=(float v){*a*=v;*b*=v;}
D void P3::operator=(vec3 v){*a=v.x;*b=v.y;*c=v.z;} D void P3::operator+=(vec3 v){*a+=v.x;*b+=v.y;*c+=v.z;} D void P3::operator*=(vec3 v){*a*=v.x;*b*=v.y;*c*=v.z;} D void P3::operator*=(float v){*a*=v;*b*=v;*c*=v;}
D float sin(float a){return ::sinf(a);}
D vec2 sin(vec2 a){return vec2(sin(a.x),sin(a.y));}D vec3 sin(vec3 a){return vec3(sin(a.x),sin(a.y),sin(a.z));}D vec4 sin(vec4 a){return vec4(sin(a.x),sin(a.y),sin(a.z),sin(a.w));}
D float cos(float a){return ::cosf(a);}
D vec2 cos(vec2 a){return vec2(cos(a.x),cos(a.y));}D vec3 cos(vec3 a){return vec3(cos(a.x),cos(a.y),cos(a.z));}D vec4 cos(vec4 a){return vec4(cos(a.x),cos(a.y),cos(a.z),cos(a.w));}
D float tan(float a){return ::tanf(a);}
D vec2 tan(vec2 a){return vec2(tan(a.x),tan(a.y));}D vec3 tan(vec3 a){return vec3(tan(a.x),tan(a.y),tan(a.z));}D vec4 tan(vec4 a){return vec4(tan(a.x),tan(a.y),tan(a.z),tan(a.w));}
D float asin(float a){return ::asinf(a);}
D vec2 asin(vec2 a){return vec2(asin(a.x),asin(a.y));}D vec3 asin(vec3 a){return vec3(asin(a.x),asin(a.y),asin(a.z));}D vec4 asin(vec4 a){return vec4(asin(a.x),asin(a.y),asin(a.z),asin(a.w));}
D float acos(float a){return ::acosf(a);}
D vec2 acos(vec2 a){return vec2(acos(a.x),acos(a.y));}D vec3 acos(vec3 a){return vec3(acos(a.x),acos(a.y),acos(a.z));}D vec4 acos(vec4 a){return vec4(acos(a.x),acos(a.y),acos(a.z),acos(a.w));}
D float atan(float a){return ::atanf(a);}
D vec2 atan(vec2 a){return vec2(atan(a.x),atan(a.y));}D vec3 atan(vec3 a){return vec3(atan(a.x),atan(a.y),atan(a.z));}D vec4 atan(vec4 a){return vec4(atan(a.x),atan(a.y),atan(a.z),atan(a.w));}
D float exp(float a){return ::expf(a);}
D vec2 exp(vec2 a){return vec2(exp(a.x),exp(a.y));}D vec3 exp(vec3 a){return vec3(exp(a.x),exp(a.y),exp(a.z));}D vec4 exp(vec4 a){return vec4(exp(a.x),exp(a.y),exp(a.z),exp(a.w));}
D float log(float a){return ::logf(a);}
D vec2 log(vec2 a){return vec2(log(a.x),log(a.y));}D vec3 log(vec3 a){return vec3(log(a.x),log(a.y),log(a.z));}D vec4 log(vec4 a){return vec4(log(a.x),log(a.y),log(a.z),log(a.w));}
D float exp2(float a){return ::exp2f(a);}
D vec2 exp2(vec2 a){return vec2(exp2(a.x),exp2(a.y));}D vec3 exp2(vec3 a){return vec3(exp2(a.x),exp2(a.y),exp2(a.z));}D vec4 exp2(vec4 a){return vec4(exp2(a.x),exp2(a.y),exp2(a.z),exp2(a.w));}
D float log2(float a){return ::log2f(a);}
D vec2 log2(vec2 a){return vec2(log2(a.x),log2(a.y));}D vec3 log2(vec3 a){return vec3(log2(a.x),log2(a.y),log2(a.z));}D vec4 log2(vec4 a){return vec4(log2(a.x),log2(a.y),log2(a.z),log2(a.w));}
D float sqrt(float a){return ::sqrtf(a);}
D vec2 sqrt(vec2 a){return vec2(sqrt(a.x),sqrt(a.y));}D vec3 sqrt(vec3 a){return vec3(sqrt(a.x),sqrt(a.y),sqrt(a.z));}D vec4 sqrt(vec4 a){return vec4(sqrt(a.x),sqrt(a.y),sqrt(a.z),sqrt(a.w));}
D float inversesqrt(float a){return (1.f/sqrtf(a));}
D vec2 inversesqrt(vec2 a){return vec2(inversesqrt(a.x),inversesqrt(a.y));}D vec3 inversesqrt(vec3 a){return vec3(inversesqrt(a.x),inversesqrt(a.y),inversesqrt(a.z));}D vec4 inversesqrt(vec4 a){return vec4(inversesqrt(a.x),inversesqrt(a.y),inversesqrt(a.z),inversesqrt(a.w));}
D float abs(float a){return ::fabsf(a);}
D vec2 abs(vec2 a){return vec2(abs(a.x),abs(a.y));}D vec3 abs(vec3 a){return vec3(abs(a.x),abs(a.y),abs(a.z));}D vec4 abs(vec4 a){return vec4(abs(a.x),abs(a.y),abs(a.z),abs(a.w));}
D float floor(float a){return ::floorf(a);}
D vec2 floor(vec2 a){return vec2(floor(a.x),floor(a.y));}D vec3 floor(vec3 a){return vec3(floor(a.x),floor(a.y),floor(a.z));}D vec4 floor(vec4 a){return vec4(floor(a.x),floor(a.y),floor(a.z),floor(a.w));}
D float ceil(float a){return ::ceilf(a);}
D vec2 ceil(vec2 a){return vec2(ceil(a.x),ceil(a.y));}D vec3 ceil(vec3 a){return vec3(ceil(a.x),ceil(a.y),ceil(a.z));}D vec4 ceil(vec4 a){return vec4(ceil(a.x),ceil(a.y),ceil(a.z),ceil(a.w));}
D float fract(float a){return (a-floorf(a));}
D vec2 fract(vec2 a){return vec2(fract(a.x),fract(a.y));}D vec3 fract(vec3 a){return vec3(fract(a.x),fract(a.y),fract(a.z));}D vec4 fract(vec4 a){return vec4(fract(a.x),fract(a.y),fract(a.z),fract(a.w));}
D float sign(float a){return (a>0.f?1.f:a<0.f?-1.f:0.f);}
D vec2 sign(vec2 a){return vec2(sign(a.x),sign(a.y));}D vec3 sign(vec3 a){return vec3(sign(a.x),sign(a.y),sign(a.z));}D vec4 sign(vec4 a){return vec4(sign(a.x),sign(a.y),sign(a.z),sign(a.w));}
D float radians(float a){return (a*0.017453292519943295f);}
D vec2 radians(vec2 a){return vec2(radians(a.x),radians(a.y));}D vec3 radians(vec3 a){return vec3(radians(a.x),radians(a.y),radians(a.z));}D vec4 radians(vec4 a){return vec4(radians(a.x),radians(a.y),radians(a.z),radians(a.w));}
D float degrees(float a){return (a*57.29577951308232f);}
D vec2 degrees(vec2 a){return vec2(degrees(a.x),degrees(a.y));}D vec3 degrees(vec3 a){return vec3(degrees(a.x),degrees(a.y),degrees(a.z));}D vec4 degrees(vec4 a){return vec4(degrees(a.x),degrees(a.y),degrees(a.z),degrees(a.w));}
D float round(float a){return ::rintf(a);}
D vec2 round(vec2 a){return vec2(round(a.x),round(a.y));}D vec3 round(vec3 a){return vec3(round(a.x),round(a.y),round(a.z));}D vec4 round(vec4 a){return vec4(round(a.x),round(a.y),round(a.z),round(a.w));}
D float trunc(float a){return ::truncf(a);}
D vec2 trunc(vec2 a){return vec2(trunc(a.x),trunc(a.y));}D vec3 trunc(vec3 a){return vec3(trunc(a.x),trunc(a.y),trunc(a.z));}D vec4 trunc(vec4 a){return vec4(trunc(a.x),trunc(a.y),trunc(a.z),trunc(a.w));}
D float pow(float a,float b){return ::powf(a,b);}
D vec2 pow(vec2 a,vec2 b){return vec2(pow(a.x,b.x),pow(a.y,b.y));}D vec3 pow(vec3 a,vec3 b){return vec3(pow(a.x,b.x),pow(a.y,b.y),pow(a.z,b.z));}D vec4 pow(vec4 a,vec4 b){return vec4(pow(a.x,b.x),pow(a.y,b.y),pow(a.z,b.z),pow(a.w,b.w));}
D float mod(float a,float b){return (a-b*floorf(a/b));}
D vec2 mod(vec2 a,vec2 b){return vec2(mod(a.x,b.x),mod(a.y,b.y));}D vec3 mod(vec3 a,vec3 b){return vec3(mod(a.x,b.x),mod(a.y,b.y),mod(a.z,b.z));}D vec4 mod(vec4 a,vec4 b){return vec4(mod(a.x,b.x),mod(a.y,b.y),mod(a.z,b.z),mod(a.w,b.w));}
D vec2 mod(vec2 a,float b){return vec2(mod(a.x,b),mod(a.y,b));}D vec3 mod(vec3 a,float b){return vec3(mod(a.x,b),mod(a.y,b),mod(a.z,b));}D vec4 mod(vec4 a,float b){return vec4(mod(a.x,b),mod(a.y,b),mod(a.z,b),mod(a.w,b));}
D float min(float a,float b){return ::fminf(a,b);}
D vec2 min(vec2 a,vec2 b){return vec2(min(a.x,b.x),min(a.y,b.y));}D vec3 min(vec3 a,vec3 b){return vec3(min(a.x,b.x),min(a.y,b.y),min(a.z,b.z));}D vec4 min(vec4 a,vec4 b){return vec4(min(a.x,b.x),min(a.y,b.y),min(a.z,b.z),min(a.w,b.w));}
D vec2 min(vec2 a,float b){return vec2(min(a.x,b),min(a.y,b));}D vec3 min(vec3 a,float b){return vec3(min(a.x,b),min(a.y,b),min(a.z,b));}D vec4 min(vec4 a,float b){return vec4(min(a.x,b),min(a.y,b),min(a.z,b),min(a.w,b));}
D float max(float a,float b){return ::fmaxf(a,b);}
D vec2 max(vec2 a,vec2 b){return vec2(max(a.x,b.x),max(a.y,b.y));}D vec3 max(vec3 a,vec3 b){return vec3(max(a.x,b.x),max(a.y,b.y),max(a.z,b.z));}D vec4 max(vec4 a,vec4 b){return vec4(max(a.x,b.x),max(a.y,b.y),max(a.z,b.z),max(a.w,b.w));}
D vec2 max(vec2 a,float b){return vec2(max(a.x,b),max(a.y,b));}D vec3 max(vec3 a,float b){return vec3(max(a.x,b),max(a.y,b),max(a.z,b));}D vec4 max(vec4 a,float b){return vec4(max(a.x,b),max(a.y,b),max(a.z,b),max(a.w,b));}
D float step(float a,float b){return (b<a?0.f:1.f);}
D vec2 step(vec2 a,vec2 b){return vec2(step(a.x,b.x),step(a.y,b.y));}D vec3 step(vec3 a,vec3 b){return vec3(step(a.x,b.x),step(a.y,b.y),step(a.z,b.z));}D vec4 step(vec4 a,vec4 b){return vec4(step(a.x,b.x),step(a.y,b.y),step(a.z,b.z),step(a.w,b.w));}
D vec2 step(float a,vec2 b){return vec2(step(a,b.x),step(a,b.y));}D vec3 step(float a,vec3 b){return vec3(step(a,b.x),step(a,b.y),step(a,b.z));}D vec4 step(float a,vec4 b){return vec4(step(a,b.x),step(a,b.y),step(a,b.z),step(a,b.w));}
D float atan(float a,float b){return ::atan2f(a,b);}
D vec2 atan(vec2 a,vec2 b){return vec2(atan(a.x,b.x),atan(a.y,b.y));}D vec3 atan(vec3 a,vec3 b){return vec3(atan(a.x,b.x),atan(a.y,b.y),atan(a.z,b.z));}D vec4 atan(vec4 a,vec4 b){return vec4(atan(a.x,b.x),atan(a.y,b.y),atan(a.z,b.z),atan(a.w,b.w));}
D int min(int a,int b){return a<b?a:b;} D int max(int a,int b){return a>b?a:b;} D int abs(int a){return a<0?-a:a;} D int clamp(int a,int b,int c){return min(max(a,b),c);} D float clamp(float a,float b,float c){return ::fminf(::fmaxf(a,b),c);} D float mix(float a,float b,float t){return a*(1.f-t)+b*t;} D float mix(float a,float b,bool t){return t?b:a;} D float smoothstep(float a,float b,float x){float t=clamp((x-a)/(b-a),0.f,1.f);return t*t*(3.f-2.f*t);} D float length(float a){return ::fabsf(a);} D float dot(float a,float b){return a*b;}
D vec2 clamp(vec2 a,float b,float c){return vec2(clamp(a.x,b,c),clamp(a.y,b,c));} D vec2 clamp(vec2 a,vec2 b,vec2 c){return vec2(clamp(a.x,b.x,c.x),clamp(a.y,b.y,c.y));} D vec2 mix(vec2 a,vec2 b,float t){return a*(1.f-t)+b*t;} D vec2 mix(vec2 a,vec2 b,vec2 t){return vec2(mix(a.x,b.x,t.x),mix(a.y,b.y,t.y));} D vec2 mix(vec2 a,vec2 b,bvec2 t){return vec2(t.x?b.x:a.x,t.y?b.y:a.y);} D vec2 smoothstep(float a,float b,vec2 x){return vec2(smoothstep(a,b,x.x),smoothstep(a,b,x.y));} D vec2 smoothstep(vec2 a,vec2 b,vec2 x){return vec2(smoothstep(a.x,b.x,x.x),smoothstep(a.y,b.y,x.y));} D float dot(vec2 a,vec2 b){return a.x*b.x+a.y*b.y;} D float length(vec2 a){return ::sqrtf(dot(a,a));} D float distance(vec2 a,vec2 b){return length(a-b);} D vec2 normalize(vec2 a){return a*(1.f/::sqrtf(dot(a,a)));} D vec2 reflect(vec2 i,vec2 n){return i-2.f*dot(n,i)*n;}
D vec3 clamp(vec3 a,float b,float c){return vec3(clamp(a.x,b,c),clamp(a.y,b,c),clamp(a.z,b,c));} D vec3 clamp(vec3 a,vec3 b,vec3 c){return vec3(clamp(a.x,b.x,c.x),clamp(a.y,b.y,c.y),clamp(a.z,b.z,c.z));} D vec3 mix(vec3 a,vec3 b,float t){return a*(1.f-t)+b*t;} D vec3 mix(vec3 a,vec3 b,vec3 t){return vec3(mix(a.x,b.x,t.x),mix(a.y,b.y,t.y),mix(a.z,b.z,t.z));} D vec3 mix(vec3 a,vec3 b,bvec3 t){return vec3(t.x?b.x:a.x,t.y?b.y:a.y,t.z?b.z:a.z);} D vec3 smoothstep(float a,float b,vec3 x){return vec3(smoothstep(a,b,x.x),smoothstep(a,b,x.y),smoothstep(a,b,x.z));} D vec3 smoothstep(vec3 a,vec3 b,vec3 x){return vec3(smoothstep(a.x,b.x,x.x),smoothstep(a.y,b.y,x.y),smoothstep(a.z,b.z,x.z));} D float dot(vec3 a,vec3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} D float length(vec3 a){return ::sqrtf(dot(a,a));} D float distance(vec3 a,vec3 b){return length(a-b);} D vec3 normalize(vec3 a){return a*(1.f/::sqrtf(dot(a,a)));} D vec3 reflect(vec3 i,vec3 n){return i-2.f*dot(n,i)*n;}
D vec4 clamp(vec4 a,float b,float c){return vec4(clamp(a.x,b,c),clamp(a.y,b,c),clamp(a.z,b,c),clamp(a.w,b,c));} D vec4 clamp(vec4 a,vec4 b,vec4 c){return vec4(clamp(a.x,b.x,c.x),clamp(a.y,b.y,c.y),clamp(a.z,b.z,c.z),clamp(a.w,b.w,c.w));} D vec4 mix(vec4 a,vec4 b,float t){return a*(1.f-t)+b*t;} D vec4 mix(vec4 a,vec4 b,vec4 t){return vec4(mix(a.x,b.x,t.x),mix(a.y,b.y,t.y),mix(a.z,b.z,t.z),mix(a.w,b.w,t.w));} D vec4 mix(vec4 a,vec4 b,bvec4 t){return vec4(t.x?b.x:a.x,t.y?b.y:a.y,t.z?b.z:a.z,t.w?b.w:a.w);} D vec4 smoothstep(float a,float b,vec4 x){return vec4(smoothstep(a,b,x.x),smoothstep(a,b,x.y),smoothstep(a,b,x.z),smoothstep(a,b,x.w));} D vec4 smoothstep(vec4 a,vec4 b,vec4 x){return vec4(smoothstep(a.x,b.x,x.x),smoothstep(a.y,b.y,x.y),smoothstep(a.z,b.z,x.z),smoothstep(a.w,b.w,x.w));} D float dot(vec4 a,vec4 b){return a.x*b.x+a.y*b.y+a.z*b.z+a.w*b.w;} D float length(vec4 a){return ::sqrtf(dot(a,a));} D float distance(vec4 a,vec4 b){return length(a-b);} D vec4 normalize(vec4 a){return a*(1.f/::sqrtf(dot(a,a)));} D vec4 reflect(vec4 i,vec4 n){return i-2.f*dot(n,i)*n;}
D vec3 cross(vec3 a,vec3 b){return vec3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
struct mat2{vec2 c[2];D mat2(){} D mat2(vec2 a,vec2 b){c[0]=a;c[1]=b;} D mat2(float a,float b,float e,float f){c[0]=vec2(a,b);c[1]=vec2(e,f);} D vec2& operator[](int i){return c[i];} D vec2 operator[](int i)const{return c[i];}};
struct mat3{vec3 c[3];D mat3(){} D explicit mat3(float a){c[0]=vec3(a,0,0);c[1]=vec3(0,a,0);c[2]=vec3(0,0,a);} D mat3(vec3 a,vec3 b,vec3 e){c[0]=a;c[1]=b;c[2]=e;} D mat3(float a,float b,float e,float f,float g,float h,float i,float j,float k){c[0]=vec3(a,b,e);c[1]=vec3(f,g,h);c[2]=vec3(i,j,k);} D explicit mat3(const mat4& m);D vec3& operator[](int i){return c[i];} D vec3 operator[](int i)const{return c[i];}};
struct mat4{vec4 c[4];D mat4(){} D explicit mat4(float a){c[0]=vec4(a,0,0,0);c[1]=vec4(0,a,0,0);c[2]=vec4(0,0,a,0);c[3]=vec4(0,0,0,a);} D mat4(vec4 a,vec4 b,vec4 e,vec4 f){c[0]=a;c[1]=b;c[2]=e;c[3]=f;} D explicit mat4(const mat3& m){c[0]=vec4(m.c[0],0.f);c[1]=vec4(m.c[1],0.f);c[2]=vec4(m.c[2],0.f);c[3]=vec4(0,0,0,1);} D vec4& operator[](int i){return c[i];} D vec4 operator[](int i)const{return c[i];}};
D mat3::mat3(const mat4& m){c[0]=vec3(m.c[0]);c[1]=vec3(m.c[1]);c[2]=vec3(m.c[2]);}
D vec2 operator*(const mat2& m,vec2 v){return m.c[0]*v.x+m.c[1]*v.y;} D vec3 operator*(const mat3& m,vec3 v){return m.c[0]*v.x+m.c[1]*v.y+m.c[2]*v.z;} D vec4 operator*(const mat4& m,vec4 v){return m.c[0]*v.x+m.c[1]*v.y+m.c[2]*v.z+m.c[3]*v.w;}
D vec2 operator*(vec2 v,const mat2& m){return vec2(dot(v,m.c[0]),dot(v,m.c[1]));} D vec3 operator*(vec3 v,const mat3& m){return vec3(dot(v,m.c[0]),dot(v,m.c[1]),dot(v,m.c[2]));} D vec4 operator*(vec4 v,const mat4& m){return vec4(dot(v,m.c[0]),dot(v,m.c[1]),dot(v,m.c[2]),dot(v,m.c[3]));}
D mat2 operator*(const mat2& a,const mat2& b){return mat2(a*b.c[0],a*b.c[1]);} D mat3 operator*(const mat3& a,const mat3& b){return mat3(a*b.c[0],a*b.c[1],a*b.c[2]);} D mat4 operator*(const mat4& a,const mat4& b){return mat4(a*b.c[0],a*b.c[1],a*b.c[2],a*b.c[3]);}
D mat3 operator*(const mat3& a,float s){return mat3(a.c[0]*s,a.c[1]*s,a.c[2]*s);} D mat4 operator*(const mat4& a,float s){return mat4(a.c[0]*s,a.c[1]*s,a.c[2]*s,a.c[3]*s);} D mat4 operator*(float s,const mat4& a){return a*s;} D mat3 operator*(float s,const mat3& a){return a*s;} D mat4 operator+(const mat4& a,const mat4& b){return mat4(a.c[0]+b.c[0],a.c[1]+b.c[1],a.c[2]+b.c[2],a.c[3]+b.c[3]);} D mat4& operator+=(mat4& a,const mat4& b){a=a+b;return a;}
D vec2& operator*=(vec2& v,const mat2& m){v=v*m;return v;} D vec3& operator*=(vec3& v,const mat3& m){v=v*m;return v;} D vec4& operator*=(vec4& v,const mat4& m){v=v*m;return v;} D void P2::operator*=(const mat2& m){vec2 v=vec2(*a,*b)*m;*a=v.x;*b=v.y;}
D mat3 transpose(const mat3& m){return mat3(m.c[0].x,m.c[1].x,m.c[2].x,m.c[0].y,m.c[1].y,m.c[2].y,m.c[0].z,m.c[1].z,m.c[2].z);} D mat4 transpose(const mat4& m){mat4 r;for(int i=0;i<4;i++)for(int j=0;j<4;j++)r.c[i][j]=m.c[j][i];return r;} D mat2 transpose(const mat2& m){return mat2(m.c[0].x,m.c[1].x,m.c[0].y,m.c[1].y);}
D float determinant(const mat3& m){return dot(m.c[0],cross(m.c[1],m.c[2]));} D mat3 inverse(const mat3& m){vec3 a=cross(m.c[1],m.c[2]),b=cross(m.c[2],m.c[0]),c=cross(m.c[0],m.c[1]);float d=1.f/dot(m.c[0],a);return transpose(mat3(a*d,b*d,c*d));}
D mat4 inverse(const mat4& M){const float* m=&M.c[0].x;float a=m[0]*m[5]-m[1]*m[4],b=m[0]*m[6]-m[2]*m[4],c=m[0]*m[7]-m[3]*m[4],d=m[1]*m[6]-m[2]*m[5],e=m[1]*m[7]-m[3]*m[5],f=m[2]*m[7]-m[3]*m[6],g=m[8]*m[13]-m[9]*m[12],h=m[8]*m[14]-m[10]*m[12],i=m[8]*m[15]-m[11]*m[12],j=m[9]*m[14]-m[10]*m[13],k=m[9]*m[15]-m[11]*m[13],l=m[10]*m[15]-m[11]*m[14];float t=1.f/(a*l-b*k+c*j+d*i-e*h+f*g);
 return mat4(vec4(m[5]*l-m[6]*k+m[7]*j,m[2]*k-m[1]*l-m[3]*j,m[13]*f-m[14]*e+m[15]*d,m[10]*e-m[9]*f-m[11]*d)*t,vec4(m[6]*i-m[4]*l-m[7]*h,m[0]*l-m[2]*i+m[3]*h,m[14]*c-m[12]*f-m[15]*b,m[8]*f-m[10]*c+m[11]*b)*t,vec4(m[4]*k-m[5]*i+m[7]*g,m[1]*i-m[0]*k-m[3]*g,m[12]*e-m[13]*c+m[15]*a,m[9]*c-m[8]*e-m[11]*a)*t,vec4(m[5]*h-m[4]*j-m[6]*g,m[0]*j-m[1]*h+m[2]*g,m[13]*b-m[12]*d-m[14]*a,m[8]*d-m[9]*b+m[10]*a)*t);}
// --- derivadas: los 4 pixeles de cada cuadrito corren juntos y se pasan el valor
D float dFdx(float v){u32 l=threadIdx.x&31u;float o=__shfl_sync(0xFu<<(l&~3u),v,l^1u);return (l&1u)?v-o:o-v;} D float dFdy(float v){u32 l=threadIdx.x&31u;float o=__shfl_sync(0xFu<<(l&~3u),v,l^2u);return (l&2u)?v-o:o-v;}
D vec2 dFdx(vec2 v){return vec2(dFdx(v.x),dFdx(v.y));} D vec2 dFdy(vec2 v){return vec2(dFdy(v.x),dFdy(v.y));} D vec3 dFdx(vec3 v){return vec3(dFdx(v.x),dFdx(v.y),dFdx(v.z));} D vec3 dFdy(vec3 v){return vec3(dFdy(v.x),dFdy(v.y),dFdy(v.z));}
D float fwidth(float v){return abs(dFdx(v))+abs(dFdy(v));} D vec2 fwidth(vec2 v){return abs(dFdx(v))+abs(dFdy(v));} D vec3 fwidth(vec3 v){return abs(dFdx(v))+abs(dFdy(v));}
// --- texturas
struct sampler2D{const Tex* t;};struct samplerCube{const Tex* t;};
D int borde(int i,int n,int m){if(m==10497){i%=n;return i<0?i+n:i;}if(m==33648){int k=2*n;i%=k;if(i<0)i+=k;return i<n?i:k-1-i;}return i<0?0:i>=n?n-1:i;}
D vec4 texel(const Tex& t,u32 o,int w,int x,int y){size_t i=o+(size_t)y*w+x;if(t.fmt==2){const u16* q=(const u16*)t.p+i*4;return vec4(h2f(q[0]),h2f(q[1]),h2f(q[2]),h2f(q[3]));}if(t.fmt==3)return ((const vec4*)t.p)[i];if(t.fmt==5)return vec4(0,0,0,((const u32*)t.p)[i]*(1.00392156862745f/16777215.f));if(t.fmt==6){float z=(u32)(((const u64*)t.p)[i]>>40)*(1.f/16777215.f);return vec4(z,0,0,1);}const u8* q=(const u8*)t.p+i*4;return vec4(q[0],q[1],q[2],q[3])*(1.f/255.f);}
D vec4 tx_niv(const Tex& t,vec2 uv,int l,int lin,int cara){int w=max(1,t.w>>l),h=max(1,t.h>>l);u32 o=t.off[l]+(u32)cara*w*h;if(!lin)return texel(t,o,w,borde((int)::floorf(uv.x*w),w,t.ws),borde((int)::floorf(uv.y*h),h,t.wt));float X=uv.x*w-.5f,Y=uv.y*h-.5f;float fx=::floorf(X),fy=::floorf(Y);float a=X-fx,b=Y-fy;int x=(int)fx,y=(int)fy;int x0=borde(x,w,t.ws),x1=borde(x+1,w,t.ws),y0=borde(y,h,t.wt),y1=borde(y+1,h,t.wt);return (texel(t,o,w,x0,y0)*(1.f-a)+texel(t,o,w,x1,y0)*a)*(1.f-b)+(texel(t,o,w,x0,y1)*(1.f-a)+texel(t,o,w,x1,y1)*a)*b;}
D vec4 tx_lod(const Tex& t,vec2 uv,float lod){if(t.niv<=1||lod<=0.f)return tx_niv(t,uv,0,t.magl,0);lod=::fminf(lod,(float)(t.niv-1));int l=(int)lod;float f=lod-l;vec4 a=tx_niv(t,uv,l,t.minl,0);if(f<=0.f||l+1>=t.niv)return a;return a*(1.f-f)+tx_niv(t,uv,l+1,t.minl,0)*f;}
D vec4 textureGrad(sampler2D s,vec2 uv,vec2 dx,vec2 dy){const Tex& t=*s.t;if(!t.p)return vec4(0,0,0,1);if(t.niv<=1)return tx_niv(t,uv,0,t.magl,0);vec2 sz=vec2((float)t.w,(float)t.h);float a=length(dx*sz),b=length(dy*sz);float M=::fmaxf(::fmaxf(a,b),1e-8f),m=::fmaxf(::fminf(a,b),1e-8f);int n=1;if(t.aniso>1&&M>1.f){n=(int)::ceilf(::fminf(M/m,(float)t.aniso));n=clamp(n,1,(int)::ceilf(M));}float lod=::log2f(M/n);if(n==1)return tx_lod(t,uv,lod);vec2 e=a>b?dx:dy;vec4 r=vec4(0.f);for(int i=0;i<n;i++)r+=tx_lod(t,uv+e*((i+.5f)/n-.5f),lod);return r*(1.f/n);}
D vec4 texture(sampler2D s,vec2 uv){const Tex& t=*s.t;if(!t.p)return vec4(0,0,0,1);if(t.niv<=1)return tx_niv(t,uv,0,t.magl,0);return textureGrad(s,uv,dFdx(uv),dFdy(uv));}
D vec4 texture(sampler2D s,vec2 uv,float){return texture(s,uv);} D vec4 textureLod(sampler2D s,vec2 uv,float l){return s.t->p?tx_lod(*s.t,uv,l):vec4(0,0,0,1);} D vec4 texture2D(sampler2D s,vec2 uv){return texture(s,uv);}
D vec4 texture(samplerCube s,vec3 r){const Tex& t=*s.t;if(!t.p)return vec4(0,0,0,1);vec3 a=abs(r);int c;float u,v,m;if(a.x>=a.y&&a.x>=a.z){m=a.x;c=r.x>0?0:1;u=r.x>0?-r.z:r.z;v=-r.y;}else if(a.y>=a.z){m=a.y;c=r.y>0?2:3;u=r.x;v=r.y>0?r.z:-r.z;}else{m=a.z;c=r.z>0?4:5;u=r.z>0?r.x:-r.x;v=-r.y;}return tx_niv(t,vec2(u/m*.5f+.5f,v/m*.5f+.5f),0,t.magl,c);} D vec4 textureCube(samplerCube s,vec3 r){return texture(s,r);}
template<class T>struct NC;template<>struct NC<float>{enum{n=1};};template<>struct NC<vec2>{enum{n=2};};template<>struct NC<vec3>{enum{n=3};};template<>struct NC<vec4>{enum{n=4};};template<>struct NC<mat3>{enum{n=9};};template<>struct NC<mat4>{enum{n=16};};template<>struct NC<mat2>{enum{n=4};};
template<class T>D void put(float* o,const T& v){const float* p=(const float*)&v;for(int i=0;i<NC<T>::n;i++)o[i]=p[i];}
template<class T>D T itp(const float* a,const float* b,const float* c,vec3 k){T r;float* p=(float*)&r;for(int i=0;i<NC<T>::n;i++)p[i]=a[i]*k.x+b[i]*k.y+c[i]*k.z;return r;}
template<class T>D T atr0(){T r;float* p=(float*)&r;for(int i=0;i<NC<T>::n;i++)p[i]=i==3?1.f:0.f;return r;}
template<class T>D T atr(const At& a,u32 vid,u32 ins){if(NC<T>::n==16){T m;if(!a.p){float* z=(float*)&m;for(int i=0;i<NC<T>::n;i++)z[i]=(i%5==0)?1.f:0.f;return m;}u32 dv=(a.info>>4)&15;return *(const T*)((const u8*)a.p+(size_t)a.paso*(dv?ins/dv:vid));}T r=atr0<T>();if(!a.p)return r;float* p=(float*)&r;u32 dv=(a.info>>4)&15,s=a.info&7,ty=a.info>>8;const u8* q=(const u8*)a.p+(size_t)a.paso*(dv?ins/dv:vid);bool nm=(a.info>>3)&1;for(u32 i=0;i<s&&i<(u32)NC<T>::n;i++){float v;if(ty==6)v=((const float*)q)[i];else if(ty==1)v=nm?q[i]/255.f:q[i];else if(ty==3)v=nm?((const u16*)q)[i]/65535.f:((const u16*)q)[i];else if(ty==2)v=nm?::fmaxf(((const short*)q)[i]/32767.f,-1.f):((const short*)q)[i];else if(ty==0)v=nm?::fmaxf(((const signed char*)q)[i]/127.f,-1.f):((const signed char*)q)[i];else v=(float)((const u32*)q)[i];p[i]=v;}return r;}
}
// --- comunes
D u32 indice(const Dib& d,u32 i){if(!d.ity)return d.ini+i;if(d.ity==0x1403u)return ((const u16*)d.idx)[i];if(d.ity==0x1405u)return ((const u32*)d.idx)[i];return ((const u8*)d.idx)[i];}
D void vertices(const Dib& d,u32 tri,u32* v){u32 per=d.n/3,ins=tri/per,k=(tri-ins*per)*3;for(int i=0;i<3;i++)v[i]=ins*d.vcnt+indice(d,k+i)-d.vmin;}
D u32 busca(const u32* pre,u32 n,u32 v){u32 a=0,b=n;while(b-a>1){u32 m=(a+b)>>1;if(pre[m]<=v)a=m;else b=m;}return a;}
D g::vec4 lee_px(const void* p,int fmt,size_t i){if(fmt==2){const u16* q=(const u16*)p+i*4;return g::vec4(h2f(q[0]),h2f(q[1]),h2f(q[2]),h2f(q[3]));}if(fmt==3)return ((const g::vec4*)p)[i];const u8* q=(const u8*)p+i*4;return g::vec4(q[0],q[1],q[2],q[3])*(1.f/255.f);}
D void pon_px(void* p,int fmt,size_t i,g::vec4 c){if(fmt==2){u64 v=(u64)f2h(c.x)|(u64)f2h(c.y)<<16|(u64)f2h(c.z)<<32|(u64)f2h(c.w)<<48;((u64*)p)[i]=v;}else if(fmt==3)((g::vec4*)p)[i]=c;else{g::vec4 k=g::clamp(c,0.f,1.f)*255.f+.5f*g::vec4(1.f);((u32*)p)[i]=(u32)k.x|(u32)k.y<<8|(u32)k.z<<16|(u32)k.w<<24;}}
D g::vec4 mezcla(g::vec4 s,g::vec4 d,int m){if(m==0)return s;float a=s.w;if(m==1)return g::vec4(s.x*a+d.x*(1-a),s.y*a+d.y*(1-a),s.z*a+d.z*(1-a),a+d.w*(1-a));if(m==2)return g::vec4(s.x*a+d.x,s.y*a+d.y,s.z*a+d.z,a*a+d.w);if(m==3)return s+d;return s+d*(1-a);}
