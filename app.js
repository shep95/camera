"use strict";
const K = {"version":"0.7.4","scot":[-0.965968,1.781575,1.314312],"V0":0.402,"MA":0.767,"MB":0.3334,"rgb2xyz":[[0.4124,0.3576,0.1805],[0.2126,0.7152,0.0722],[0.0193,0.1192,0.9505]],"xyz2rgb":[[3.2406,-1.5372,-0.4986],[-0.9689,1.8758,0.0415],[0.0557,-0.204,1.057]],"dark":{"ROD_FINAL":-5.0,"C_PLATEAU":-2.5,"C0":2.0,"TAU_C":3.3380820069533406,"TAU_R":10.252026420233596,"R0":4.948490465032814},"cut_logL":[-6.0,-5.75,-5.5,-5.25,-5.0,-4.75,-4.5,-4.25,-4.0,-3.75,-3.5,-3.25,-3.0,-2.75,-2.5,-2.25,-2.0,-1.75,-1.5,-1.25,-1.0,-0.75,-0.5,-0.25,0.0,0.25,0.5,0.75,1.0,1.25,1.5,1.75,2.0,2.25,2.5,2.75,3.0,3.25,3.5,3.75,4.0,4.25,4.5,4.75,5.0],"cut_ages":[20,30,40,50,60,70,80],"cut":[[0.8844,1.6104,2.3863,3.2979,4.3844,5.6577,7.1005,8.6722,10.3219,12.0036,13.6842,15.3442,16.9757,18.5785,20.1583,21.7245,23.2892,24.8667,26.4723,28.1213,29.8274,31.601,33.4465,35.3601,37.3286,39.3285,41.3287,43.2931,45.1851,46.9705,48.6189,50.1037,51.4026,52.5005,53.3931,54.0911,54.6185,55.0068,55.2886,55.4921,55.6396,55.7474,55.827,55.8865,55.9315],[0.6985,1.4446,2.2006,3.0815,4.1359,5.3854,6.8227,8.413,10.105,11.8472,13.5997,15.3367,17.0458,18.724,20.3747,22.006,23.6291,25.2571,26.9043,28.5848,30.3111,32.0926,33.9327,35.8276,37.7648,39.723,41.6742,43.5867,45.4282,47.1679,48.7776,50.2311,51.505,52.5818,53.4557,54.136,54.6468,55.0202,55.289,55.4817,55.6205,55.7212,55.7954,55.8506,55.8923],[0.4595,1.268,2.0072,2.8554,3.8722,5.0889,6.5092,8.1068,9.8329,11.6318,13.4559,15.2727,17.0636,18.822,20.5487,22.2499,23.9356,25.6176,27.3089,29.0227,30.7703,32.5598,34.3944,36.2704,38.1762,40.0932,41.997,43.8599,45.6538,47.3512,48.9257,50.3512,51.6026,52.6605,53.5169,54.1804,54.675,55.0335,55.2894,55.4713,55.6012,55.695,55.7636,55.8145,55.8528],[0.1,1.0761,1.8048,2.6197,3.594,4.7689,6.1595,7.7508,9.4994,11.3479,13.2414,15.1391,17.0157,18.8592,20.6671,22.4435,24.1964,25.9363,27.6751,29.4245,31.1949,32.9936,34.8234,36.681,38.5566,40.4342,42.2931,44.1098,45.86,47.5193,49.0625,50.4634,51.6952,52.7363,53.5767,54.2241,54.7029,55.0468,55.2898,55.4609,55.582,55.6687,55.7317,55.7782,55.813],[0.1,0.8596,1.5916,2.374,3.3021,4.4265,5.7741,7.3429,9.0988,10.9857,12.9431,14.9211,16.8859,18.819,20.7137,22.5707,24.396,26.1986,27.9887,29.777,31.5728,33.3828,35.2096,37.051,38.8989,40.7403,42.5582,44.3333,46.0447,47.6707,49.1872,50.5672,51.7827,52.8092,53.635,54.2672,54.7307,55.0601,55.2903,55.4505,55.5627,55.6423,55.6997,55.7418,55.7731],[0.1,0.5932,1.3639,2.1175,2.9967,4.063,5.3542,6.8822,8.6261,10.5355,12.5468,14.6011,16.6548,18.6814,20.668,22.6116,24.5152,26.3859,28.2324,30.064,31.8891,33.7139,35.5414,37.3703,39.1949,41.005,42.7876,44.527,46.2057,47.8041,49.2988,50.6624,51.8646,52.879,53.6918,54.3097,54.7583,55.0733,55.2907,55.44,55.5433,55.6158,55.6675,55.7051,55.7329],[0.1,0.1,1.1142,1.8481,2.6779,3.6796,4.9015,6.3693,8.0779,9.988,12.0371,14.1591,16.2995,18.4217,20.5051,22.5413,24.5299,26.4753,28.3845,30.2654,32.1255,33.9708,35.8047,37.6273,39.435,41.2212,42.976,44.6873,46.3405,47.9178,49.3965,50.7482,51.9409,52.9456,53.7471,54.3516,54.7857,55.0865,55.2911,55.4295,55.5239,55.5892,55.6352,55.6683,55.6925]],"ROD_MAX_CPD":4.8,"KSIG":0.34154110079122185};

/* ---------- eye model, javascript side (mirrors the python reference) ---------- */
const Eye = {
  pupil(L, fovDeg, age) {
    const a = Math.PI * (fovDeg / 2) ** 2, x = (Math.max(L, 1e-9) * a / 846) ** 0.41;
    const d = 7.75 - 5.75 * x / (x + 2), y = age < 20 ? 19.291 + 44.03 * Math.exp(-age / 4.8441) : age;
    return d + (y - 28.58) * (0.02132 - 0.009562 * d);
  },
  lens(age) {
    const a = Math.max(age, 20), d = a <= 60 ? 0.012 * (a - 32) : 0.012 * 28 + 0.040 * (a - 60);
    return 10 ** (-0.5 * d);
  },
  logThr(t) { const D = K.dark; return Math.min(D.C_PLATEAU + D.C0 * Math.exp(-t / D.TAU_C), D.ROD_FINAL + D.R0 * Math.exp(-t / D.TAU_R)); },
  rod(t) { return 1 - Math.exp(-t / K.dark.TAU_R); },
  cutTable(age) {
    const ages = K.cut_ages, i = Math.max(0, Math.min(ages.length - 2, Math.floor((age - ages[0]) / (ages[1] - ages[0]))));
    const w = Math.max(0, Math.min(1, (age - ages[i]) / (ages[i + 1] - ages[i])));
    return K.cut[i].map((v, j) => v * (1 - w) + K.cut[i + 1][j] * w);
  },
  glare(ppd, w, h, age, p, maxLod) {
    const c = 1 + (age / 62.5) ** 4, k0 = 2 * Math.PI * (Math.PI / 180) ** 2, W = [], Lod = [];
    const t0 = Math.max(0.1, 0.5 / ppd), far = Math.hypot(w, h) / ppd;
    for (let k = 0; k < 14 && t0 * 2 ** k < far; k++) {
      const a = t0 * 2 ** k, b = 2 * a;
      W.push(k0 * (10 * (1 / a - 1 / b) + c * (5 * Math.log(b / a) + 0.1 * p * (b - a)) + 0.00125 * p * (b * b - a * a)));
      Lod.push(Math.max(0, Math.min(maxLod, Math.log2(2 * b * ppd))));
    }
    return { W, Lod };
  },
  W: 10 ** 1.255,
  ltp(x) { return x <= -2.6 ? -0.72 : x >= 1.9 ? x - 1.255 : (0.249 * x + 0.65) ** 2.7 - 0.72; },
  display(L) { // [assumption] you look at the screen in the same light as the scene
    const white = Math.max(20, Math.min(400, 5 * L));
    const s = L >= 30 ? [1, 0.69, 1] : L >= 0.5 ? [0.9, 0.59, 0.9] : [0.8, 0.525, 0.8];
    return [s[0], s[1], s[2], white * 0.2];
  },
};

/* ---------- shaders ---------- */
const n_ = 0.2, NBB = 0.725 * (1 / n_) ** 0.2, ZZ = 1.48 + Math.sqrt(n_), CK = (1.64 - 0.29 ** n_) ** 0.73;
const f = v => { const s = String(v); return /[.e]/.test(s) ? s : s + ".0"; };
const v3 = a => `vec3(${a.map(f).join(",")})`;
const VS = `#version 300 es
out vec2 vUV; void main(){ vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2)); vUV=p; gl_Position=vec4(p*2.-1.,0.,1.); }`;
const FS0 = `#version 300 es
precision highp float; precision highp sampler2D; uniform sampler2D uSrc,uPrev; uniform float uNmax,uReset; uniform float uSigB[4]; uniform vec2 uShift; in vec2 vUV; out vec4 o;
vec3 dec(vec3 c){ return mix(c/12.92, pow((c+.055)/1.055, vec3(2.4)), step(.04045,c)); }
vec3 enc(vec3 c){ return mix(c*12.92, 1.055*pow(max(c,0.),vec3(1./2.4))-.055, step(.0031308,c)); }
float mx3(vec3 v){ return max(abs(v.r),max(abs(v.g),abs(v.b))); }
void main(){ // reconstruction: scene estimate from many frames (rgb = running mean, a = frames gathered)
  vec3 cs=texture(uSrc,vUV).rgb, c=dec(cs); vec2 pu=vUV+uShift;                    // falcon: where this point was last frame
  if(uReset>.5||uNmax<=1.||any(lessThan(pu,vec2(0.)))||any(greaterThan(pu,vec2(1.)))){ o=vec4(c,1.); return; }
  vec4 P=textureLod(uPrev,pu,0.); float n=max(P.a,1.); vec3 pe=enc(P.rgb);
  float lv=clamp(dot(pe,vec3(.2126,.7152,.0722))*4.-.5,0.,3.); int li=int(min(floor(lv),2.));     // owl §03a: grain grows with brightness
  float s1=mix(uSigB[li],uSigB[li+1],lv-float(li))*sqrt(1.+1./n);
  float r=mx3(cs-pe), rp=mx3(textureLod(uSrc,vUV,2.).rgb-enc(textureLod(uPrev,pu,2.).rgb));  // verification: residual vs the estimate
  float ev=max(smoothstep(3.6,4.8,r/s1), smoothstep(3.,5.,rp/(s1*.5+.003)));  // camera grain is smeared over neighbours, so the pooled test is looser     // dragonfly: change beyond the noise = real event
  float nn=mix(min(n+1.,uNmax),1.,ev);
  o=vec4(P.rgb+(c-P.rgb)/nn, nn); }`;                                              // owl: running mean, noise falls as 1/sqrt(n)
const FSM = `#version 300 es
precision highp float; precision highp sampler2D; uniform sampler2D uSrc; uniform vec2 uSize; uniform float uStep; out vec4 o;
void main(){ ivec2 p=ivec2(gl_FragCoord.xy);   // one small block: a 96x54 copy of the frame, then 15 samples of 32x32
  if(p.y<54){ o= p.x<96 ? textureLod(uSrc,(vec2(p)+.5)/vec2(96.,54.),log2(uSize.x/96.)) : vec4(0.); return; }
  // the samples are taken at the same size the reconstruction works at (uStep camera pixels per working pixel),
  // so the grain that is measured is the grain that is tested against. measuring at full size read it too high.
  vec2 c=(vec2(float(p.x/32),float((p.y-54)/32))+.5)/vec2(5.,3.)+(vec2(float(p.x%32),float((p.y-54)%32))-15.5)*uStep/uSize;
  o=textureLod(uSrc,clamp(c,vec2(0.),vec2(1.)),log2(max(uStep,1.))); }`;
const FS1 = `#version 300 es
precision highp float; precision highp sampler2D; uniform sampler2D uSrc; uniform float uBoost; in vec2 vUV;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
void main(){ vec3 l=textureLod(uSrc,vUV,0.).rgb; float mx=min(l.r,min(l.g,l.b));
  if(uBoost>1.){ vec3 l1=textureLod(uSrc,vUV,1.).rgb, l4=textureLod(uSrc,vUV,4.).rgb;   // only small blown-out spots are lights; a large blown area is a surface
    l*=mix(1.,uBoost,smoothstep(.92,1.,min(mx,min(l1.r,min(l1.g,l1.b))))*(1.-smoothstep(.3,.6,min(l4.r,min(l4.g,l4.b))))); }
  vec3 x=vec3(dot(l,${v3(K.rgb2xyz[0])}),dot(l,${v3(K.rgb2xyz[1])}),dot(l,${v3(K.rgb2xyz[2])}));
  o0=vec4(x,1.); o1=vec4(log(max(x.y,1e-4))*.4342944819, log(max(dot(x,${v3(K.scot)}),1e-5))*.4342944819,0.,1.); }`;
const FS2 = `#version 300 es
precision highp float; precision highp sampler2D;
uniform sampler2D uXYZ, uLog; uniform vec2 uRes; uniform float uDB,uMaxLod,uAdaptLod,uScene,uLens,uRod,uThr,uLW,uFollow,uPPD,uAcuity;
uniform vec2 uTint; uniform int uNG; uniform float uGW[14]; uniform float uGL[14]; uniform float uCut[${K.cut_logL.length}]; uniform vec4 uDisp;
in vec2 vUV; out vec4 o;
const float V0=${f(K.V0)}, MA=${f(K.MA)}, MB=${f(K.MB)}, NBB=${f(NBB)}, ZZ=${f(ZZ)}, CK=${f(CK)};
const vec3 SC=${v3(K.scot)}; const vec2 D65=vec2(.3127,.3290);
const mat3 M16=mat3(.401288,-.250268,-.002079, .650173,1.204414,.048952, -.051461,.045854,.953127);
const mat3 M16I=mat3(1.86206786,.38752654,-.0158415, -1.01125463,.62144744,-.03412294, .14918678,-.00897399,1.04996444);
float l10(float x){ return log(x)*.4342944819; }
vec4 blur(sampler2D t, vec2 uv, float lod){ vec2 px=exp2(lod)/uRes*.75; vec4 s=vec4(0.);
  for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++) s+=textureLod(t,uv+vec2(float(i),float(j))*px,lod); return s/9.; }
vec4 blurE(sampler2D t, vec2 uv, float lod){ // edge-aware: adaptation does not leak across a strong edge (no halo at the horizon)
  vec2 px=exp2(lod)/uRes*.75; vec4 c=textureLod(t,uv,min(lod,2.)), s=vec4(0.); float w=0.;
  for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++){ vec4 v=textureLod(t,uv+vec2(float(i),float(j))*px,lod); float d=v.r-c.r, k=exp(-d*d/.18)+1e-4; s+=v*k; w+=k; }
  return s/w; }
float lmes(float m,float Lp,float Ls){ return (m*Lp+(1.-m)*Ls*V0)/(m+(1.-m)*V0); }
float mesM(float Lp,float Ls){ Lp=max(Lp,1e-12); Ls=max(Ls,1e-12); float lo=0.,hi=1.;
  for(int i=0;i<26;i++){ float mid=.5*(lo+hi); if(MA+MB*l10(lmes(mid,Lp,Ls))-mid>0.) lo=mid; else hi=mid; }
  float m=clamp(.5*(lo+hi),0.,1.); if(Lp>=5.) m=1.; if(Ls<=.005) m=0.; return m; }
float FL(float LA){ float k=1./(5.*LA+1.); float k4=k*k*k*k; return .2*k4*5.*LA+.1*(1.-k4)*(1.-k4)*pow(5.*LA,1./3.); }
vec3 comp(vec3 x,float fl){ vec3 p=pow(fl*abs(x)/100.,vec3(.42)); return 400.*sign(x)*p/(27.13+p)+.1; }
void vc(vec3 w,float LA,float F,out vec3 D,out float fl,out float Aw){ vec3 rw=M16*w;
  float d=clamp(F*(1.-(1./3.6)*exp((-LA-42.)/92.)),0.,1.); D=d*w.y/rw+1.-d; fl=FL(LA);
  vec3 a=comp(D*rw,fl); Aw=(2.*a.r+a.g+.05*a.b-.305)*NBB; }
float ltp(float x){ return x<=-2.6 ? -.72 : x>=1.9 ? x-1.255 : pow(.249*x+.65,2.7)-.72; }
float lts(float x){ return x<=-3.94 ? -2.86 : x>=-1.44 ? x-.395 : pow(.405*x+1.6,2.18)-2.86; }
float cut(float logL){ float t=clamp((logL-(${f(K.cut_logL[0])}))/${f(K.cut_logL[1] - K.cut_logL[0])},0.,${f(K.cut_logL.length - 1)});
  int i=int(min(floor(t),${f(K.cut_logL.length - 2)})); return mix(uCut[i],uCut[i+1],t-float(i)); }
void main(){
  vec3 x=texture(uXYZ,vUV).rgb, veil=vec3(0.);
  for(int i=0;i<14;i++){ if(i>=uNG) break; veil+=uGW[i]*textureLod(uXYZ,vUV,uGL[i]).rgb; }
  x+=veil; x.z*=uLens;
  vec2 gl=textureLod(uLog,vUV,uMaxLod).rg; float s=uScene/pow(10.,gl.r);
  vec2 ll= uAdaptLod>=uMaxLod ? gl : blurE(uLog,vUV,uAdaptLod).rg;
  float LaP=(pow(10.,ll.r)+veil.y)*s, LaS=(pow(10.,ll.g)+max(dot(veil,SC),0.))*s;
  float m=mesM(LaP,LaS), LaM=lmes(m,max(LaP,1e-12),max(LaS,1e-12));
  float gP=pow(10.,gl.r)*s, gS=pow(10.,gl.g)*s, mG=mesM(gP,gS), LaG=lmes(mG,gP,gS);
  float mE=1.-(1.-m)*uRod;
  float u=cut(l10(max(LaM,1e-9))), ue=pow(u,mE)*pow(min(u,${f(K.ROD_MAX_CPD)}),1.-mE);
  if(uAcuity>0.&&ue/3.<uPPD*.5){ // colour is seen at about a third of the sharpness of brightness: take colour from a softer copy
    float lc=min(log2(max(${f(K.KSIG)}/(ue/3.)*uPPD*3.4641,1e-3)),uMaxLod);
    if(lc>.3){ vec3 xb=blur(uXYZ,vUV,lc).rgb+veil; xb.z*=uLens; x=xb*(x.y/max(xb.y,1e-6)); } }
  float Lp=max(x.y*s,1e-9), Ls=max(dot(x,SC)*s,0.), Lm=lmes(mE,Lp,Ls);
  vec3 av=textureLod(uXYZ,vUV,uMaxLod).rgb; av.z*=uLens; vec2 wxy=D65+uFollow*mG*(av.xy/(av.x+av.y+av.z)-D65);
  vec3 white=vec3(wxy.x/wxy.y,1.,(1.-wxy.x-wxy.y)/wxy.y)*100.;
  float tp=pow(10.,ltp(l10(max(gP,1e-9)))), ts=pow(10.,lts(l10(max(gS,1e-9))));
  float fr=min(.2,.2*uDB/${f(10**1.255)}*LaG*(1./tp+clamp(1.-(l10(max(gS,1e-9))+2.)/3.,0.,1.)*uRod/ts)); // night is shown dark (ferwerda 1996)
  float Lw=pow(LaG,1.-uLW)*pow(max(LaM,1e-9),uLW)/fr;
  vec3 rel=x*s*(Lm/Lp)/Lw*100.; vec3 r2=rel/max(rel.y/400.,1.);
  vec3 D; float fl,Aw; vc(white,max(LaM,1e-4),1.,D,fl,Aw);
  vec3 ra=comp(D*(M16*r2),fl);
  float a=ra.r-12.*ra.g/11.+ra.b/11., b=(ra.r+ra.g-2.*ra.b)/9., h=atan(b,a), et=.25*(cos(2.+h)+3.8);
  float A=(2.*ra.r+ra.g+.05*ra.b-.305)*NBB, J= A>0. ? 100.*pow(A/Aw,.69*ZZ) : 0.;
  float t=(50000./13.*NBB)*et*sqrt(a*a+b*b)/(ra.r+ra.g+1.05*ra.b);
  float M=pow(max(t,0.),.9)*sqrt(J/100.)*CK*pow(fl,.25);
  vec3 disp=vec3(0.);
  if(J>0.){ vec3 D2; float fl2,Aw2; vec3 dw=vec3(D65.x/D65.y,1.,(1.-D65.x-D65.y)/D65.y)*100.; vc(dw,uDisp.w,uDisp.x,D2,fl2,Aw2);
    float C=M/pow(max(fl2,fl),.25), t2=pow(C/(sqrt(J/100.)*CK),1./.9), A2=Aw2*pow(J/100.,1./(uDisp.y*ZZ));
    float p2=A2/NBB+.305, p3=1.05, a2=0., b2=0.;
    if(t2>1e-9){ float p1=(50000./13.*uDisp.z*NBB*et)/t2, sh=sin(h), ch=cos(h), nn=p2*(2.+p3)*(460./1403.);
      if(abs(sh)>=abs(ch)){ b2=nn/(p1/sh+(2.+p3)*(220./1403.)*(ch/sh)-27./1403.+p3*(6300./1403.)); a2=b2*ch/sh; }
      else { a2=nn/(p1/ch+(2.+p3)*(220./1403.)-(27./1403.-p3*(6300./1403.))*(sh/ch)); b2=a2*sh/ch; } }
    vec3 r=vec3(460.*p2+451.*a2+288.*b2,460.*p2-891.*a2-261.*b2,460.*p2-220.*a2-6300.*b2)/1403.-.1;
    disp=M16I*((sign(r)*100./fl2*pow(27.13*abs(r)/(400.-abs(r)),vec3(1./.42)))/D2); }
  if(any(isnan(disp))||any(isinf(disp))||any(lessThan(disp,vec3(0.)))) disp=vec3(95.047,100.,108.883)*clamp(rel.y/100.,0.,1.);
  vec2 xy=disp.xy/(disp.x+disp.y+disp.z+1e-12); xy=xy*mE+uTint*(1.-mE);
  float vx=Lm/uThr, Y=disp.y*vx*vx/(1.+vx*vx);
  vec3 outc= (Y>0.&&xy.y>1e-6) ? vec3(xy.x*Y/xy.y,Y,(1.-xy.x-xy.y)*Y/xy.y) : vec3(0.);
  float sig= ue>=uPPD*.5 ? 0. : ${f(K.KSIG)}/ue*uPPD;
  o=vec4(outc, uAcuity*max(0.,log2(max(sig*3.4641,1e-3)))); }`;
const FS3 = `#version 300 es
precision highp float; precision highp sampler2D; uniform sampler2D uDispT,uSrc,uAcc; uniform vec2 uRes; uniform float uSplit,uMirror; in vec2 vUV; out vec4 o;
vec3 enc(vec3 c){ return mix(c*12.92, 1.055*pow(c,vec3(1./2.4))-.055, step(.0031308,c)); }
void main(){
  if(uSplit<-1.5){ o=vec4(vec3(textureLod(uAcc,vUV,0.).a/32.),1.); return; }   // test view: how many frames each pixel has gathered
  if(uSplit<0.){ o=vec4(enc(clamp(textureLod(uAcc,vUV,0.).rgb,0.,1.)),1.); return; }   // test view: the reconstructed scene, before the eye model
  float sx=uMirror>.5 ? 1.-vUV.x : vUV.x;
  if(sx<uSplit){ o=vec4(texture(uSrc,vUV).rgb,1.); }
  else { float lod=textureLod(uDispT,vUV,0.).a; vec3 x;
    if(lod<.01) x=textureLod(uDispT,vUV,0.).rgb;
    else { vec2 px=exp2(lod)/uRes*.75; x=vec3(0.); for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++) x+=textureLod(uDispT,vUV+vec2(float(i),float(j))*px,lod).rgb; x/=9.; }
    x/=100.; vec3 l=vec3(dot(x,${v3(K.xyz2rgb[0])}),dot(x,${v3(K.xyz2rgb[1])}),dot(x,${v3(K.xyz2rgb[2])}));
    o=vec4(enc(clamp(l,0.,1.)),1.); }
  if(uSplit>0.&&uSplit<1.&&abs(sx-uSplit)*uRes.x<1.) o=vec4(vec3(.85),1.); }`;

/* ---------- renderer ---------- */
const $ = id => document.getElementById(id);
const canvas = $("c");
const gl = canvas.getContext("webgl2", { preserveDrawingBuffer: true, antialias: false, alpha: false });
const state = { scene: 1.7, mins: 10, age: 30, iris: 0.5, fov: 65, glare: true, boost: 1, acuity: true, smooth: true, split: 0,
                localAdapt: true, adaptDeg: 2.0, localWhite: 0.3, follow: 0, tint: [0.300, 0.315] };
let src = null, video = null, W = 0, H = 0, T = {}, P = {}, dirty = true, ok = false, track = null;
const auto = { on: true, last: 0, prev: null, how: "", lastT: 0, vt: -1, g: null, kP: 1, yAtt: null,
  fps: 0, tPrev: 0, obs: { sigma: 1.2, sigB: [1.2, 1.2, 1.2, 1.2], seen: [0, 0, 0, 0], nmax: 1, sx: 0, sy: 0, rx: 0, ry: 0, reset: true, u: 0, v: 0 }, jump: 0 };
let frameNew = false, uploaded = false;
const MW = 160, MH = 150;
let facing = "environment", wantCam = false, lock = null, cap = 1920, slow = 0, lastR = 0, cams = 0, paced = 0, burst = null, lastSave = null;
const VERSION = K.version;

function say(t, retry) { $("msg").textContent = t; $("bcam").hidden = !retry; }
function prog(fs) {
  const p = gl.createProgram();
  for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) {
    const sh = gl.createShader(t); gl.shaderSource(sh, s); gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh));
    gl.attachShader(p, sh);
  }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const u = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const nm = gl.getActiveUniform(p, i).name.replace("[0]", ""); u[nm] = gl.getUniformLocation(p, nm); }
  return { p, u };
}
function tex(w, h, fmt) {
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
  if (fmt) gl.texStorage2D(gl.TEXTURE_2D, Math.floor(Math.log2(Math.max(w, h))) + 1, fmt, w, h);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, fmt ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  return t;
}
function fbo(ts) {
  const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
  ts.forEach((t, i) => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t, 0));
  gl.drawBuffers(ts.map((_, i) => gl.COLOR_ATTACHMENT0 + i));
  if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw new Error("this device can't run the eye model (no float render targets).");
  return fb;
}
canvas.addEventListener("webglcontextlost", e => { e.preventDefault(); ok = false; }); // phone took the graphics away: wait, don't die
canvas.addEventListener("webglcontextrestored", () => { try { T = {}; P = {}; W = H = 0; init(); if (src && src !== video) { resize(src.width, src.height); } dirty = true; } catch (e) { say(e.message); show(false); } });
function init() {
  if (!gl) throw new Error("this browser has no webgl2, which the eye model needs.");
  if (!gl.getExtension("EXT_color_buffer_float") && !gl.getExtension("EXT_color_buffer_half_float")) throw new Error("this device can't run the eye model (no float render targets).");
  P.z = prog(FS0); P.m = prog(FSM); P.a = prog(FS1); P.b = prog(FS2); P.c = prog(FS3);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  T.src = tex(); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  T.meas = tex(MW, MH, gl.RGBA8); T.fm = fbo([T.meas]); ok = true;
}
function resize(w, h) {
  if (w === W && h === H) return;
  for (const k of ["xyz", "log", "disp", "acc0", "acc1"]) if (T[k]) gl.deleteTexture(T[k]);
  W = w; H = h; canvas.width = w; canvas.height = h;
  T.xyz = tex(w, h, gl.RGBA16F); T.log = tex(w, h, gl.RGBA16F); T.disp = tex(w, h, gl.RGBA16F);
  T.fa = fbo([T.xyz, T.log]); T.fb = fbo([T.disp]);
  T.acc0 = tex(w, h, gl.RGBA16F); T.acc1 = tex(w, h, gl.RGBA16F); T.fz = [fbo([T.acc0]), fbo([T.acc1])]; T.ai = 0; T.fresh = true;
}
function bind(unit, t) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); }
function upload() { bind(0, T.src); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); gl.generateMipmap(gl.TEXTURE_2D); uploaded = true; }
function render(force) {
  if (!ok || !src) return;
  // [assumption] at night the camera is at full gain, so a pixel blown out in every channel is a light far
  // brighter than recorded: up to 16x in the dark, 1x in a lit room. it gives the eye-glow light to scatter.
  if (auto.on) state.boost = 1 + 15 * Math.max(0, Math.min(1, (1.5 - state.scene) / 2.5));
  const s = state, L = 10 ** s.scene, maxLod = Math.floor(Math.log2(Math.max(W, H))), ppd = Math.max(W, H) / s.fov;
  gl.viewport(0, 0, W, H);
  if (force || ((T.fresh || frameNew) && !s.freeze)) {
    if (!uploaded) upload();
    uploaded = false;
    // 0: reconstruct the scene from many frames before the eye looks at it (aureon: owl, falcon, dragonfly, verification)
    const live = src === video && s.smooth && !T.fresh, o = auto.obs;
    bind(4, T["acc" + T.ai]); gl.bindFramebuffer(gl.FRAMEBUFFER, T.fz[T.ai ^ 1]); gl.useProgram(P.z.p);
    gl.uniform1i(P.z.u.uSrc, 0); gl.uniform1i(P.z.u.uPrev, 4); gl.uniform1f(P.z.u.uNmax, live ? o.nmax : 1); gl.uniform1fv(P.z.u.uSigB, o.sigB.map(v => Math.max(v, 0.6) / 255));
    gl.uniform1f(P.z.u.uReset, live && !o.reset ? 0 : 1); gl.uniform2f(P.z.u.uShift, -o.sx / W, o.sy / H); gl.drawArrays(gl.TRIANGLES, 0, 3);
    T.ai ^= 1; T.fresh = false; frameNew = false; bind(4, T["acc" + T.ai]); gl.generateMipmap(gl.TEXTURE_2D);
  }
  // 1: camera pixels -> scene light (relative), cone + rod logs
  gl.bindFramebuffer(gl.FRAMEBUFFER, T.fa); gl.useProgram(P.a.p);
  gl.uniform1i(P.a.u.uSrc, 4); gl.uniform1f(P.a.u.uBoost, s.boost); gl.drawArrays(gl.TRIANGLES, 0, 3);
  bind(1, T.xyz); gl.generateMipmap(gl.TEXTURE_2D); bind(2, T.log); gl.generateMipmap(gl.TEXTURE_2D);
  // 2: the eye
  const u = P.b.u, g = s.glare ? Eye.glare(ppd, W, H, s.age, s.iris, maxLod) : { W: [], Lod: [] };
  gl.bindFramebuffer(gl.FRAMEBUFFER, T.fb); gl.useProgram(P.b.p);
  gl.uniform1i(u.uXYZ, 1); gl.uniform1i(u.uLog, 2); gl.uniform2f(u.uRes, W, H); gl.uniform1f(u.uMaxLod, maxLod);
  gl.uniform1f(u.uAdaptLod, s.localAdapt ? Math.min(maxLod, Math.max(0, Math.log2(s.adaptDeg * ppd * 3.4641))) : maxLod);
  gl.uniform1f(u.uScene, L); gl.uniform1f(u.uLens, 1); /* lens yellowing is not shown as a tint: people are adapted to their own lens */ gl.uniform1f(u.uRod, Eye.rod(s.mins)); gl.uniform1f(u.uThr, 10 ** Eye.logThr(s.mins));
  gl.uniform1f(u.uLW, s.localWhite); gl.uniform1f(u.uFollow, s.follow); gl.uniform1f(u.uPPD, ppd); gl.uniform1f(u.uAcuity, s.acuity ? 1 : 0);
  gl.uniform2f(u.uTint, s.tint[0], s.tint[1]); gl.uniform1i(u.uNG, g.W.length);
  if (g.W.length) { gl.uniform1fv(u.uGW, new Float32Array(g.W)); gl.uniform1fv(u.uGL, new Float32Array(g.Lod)); }
  gl.uniform1fv(u.uCut, new Float32Array(Eye.cutTable(s.age))); const dsp = Eye.display(L), dw = dsp[3] / 0.2; gl.uniform4fv(u.uDisp, dsp); gl.uniform1f(u.uDB, 2 * Eye.W * 10 ** Eye.ltp(Math.log10(dw / 2)) / dw);
  gl.drawArrays(gl.TRIANGLES, 0, 3);
  bind(3, T.disp); gl.generateMipmap(gl.TEXTURE_2D);
  // 3: to the screen
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.useProgram(P.c.p);
  gl.uniform1i(P.c.u.uDispT, 3); gl.uniform1i(P.c.u.uSrc, 0); gl.uniform1i(P.c.u.uAcc, 4); gl.uniform2f(P.c.u.uRes, W, H); gl.uniform1f(P.c.u.uSplit, s.split); gl.uniform1f(P.c.u.uMirror, $("app").classList.contains("mirror") ? 1 : 0);
  gl.drawArrays(gl.TRIANGLES, 0, 3);
}
function fit(w, h, cap) { const k = Math.min(1, cap / Math.max(w, h)); return [Math.max(2, Math.round(w * k)), Math.max(2, Math.round(h * k))]; }
function loop(now) {
  if (video && video.readyState >= 2) {
    const [w, h] = fit(video.videoWidth, video.videoHeight, burst ? 4096 : cap);
    if (w > 2) {
      resize(w, h); src = video;
      if ((auto.rvfc ? auto.fresh : video.currentTime !== auto.vt) && !state.freeze) { auto.vt = video.currentTime; auto.fresh = false; frameNew = true; if (ok) { upload(); observe(now); } if (auto.on && now - auto.last > 400) { auto.last = now; meter(now); }
        if (lastR && !burst && ++paced > 10) { slow += ((now - lastR > 70 ? 1 : 0) - slow) * 0.05; if (slow > 0.6 && cap > 960) { cap = cap > 1280 ? 1280 : 960; slow = 0; } } // slow phone: smaller live picture
        if (burst && --burst.left <= 0) { const b = burst; burst = null; dirty = false; render(); b.done(); }   // burst gathered at full size: hand over
        lastR = now; dirty = true; }
    }
  }
  if (dirty && ok) { dirty = false; try { render(); } catch (e) { ok = false; show(false); say(e.message); } }
  requestAnimationFrame(loop);
}

/* ---------- aureon cycle (theory §14), run on every new frame, before the eye model ----------
   01 observe      new camera frame                                   loop()
   02 measure      noise sigma, motion (u,v), light                   observe(): owl_engine, falcon_engine
   03 allocate     attention per region, softmax                      observe(): chameleon_engine
   04 reconstruct  running mean of aligned frames                     shader FS0: owl_engine + falcon_engine
   05 verify       residual vs noise; change beyond it = real event   shader FS0: verification_engine, dragonfly_engine
   06 adapt        frames to gather from measured noise; kalman light observe()/meter(): adaptive_observation_engine
   not active (no sensor for them on one rgb camera): mantis_engine, thermal_engine, spatial_engine, eagle optics. */
const GW = 96, GH = 54;
const PN = 32, PX = 5, PY = 3, PC = PX * PY;   // 15 small full-size samples spread over the picture, to measure grain where it is
const m2 = document.createElement("canvas").getContext("2d", { willReadFrequently: true }); m2.canvas.width = Math.max(GW, PX * PN); m2.canvas.height = GH + PY * PN;
const KY = [0.2126, 0.7152, 0.0722];
const lin = c => { c /= 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
function observe(now) {
  const t0 = performance.now();
  const ew = video.videoWidth, eh = video.videoHeight, o = auto.obs;
  // the frame is already on the graphics chip. measuring it there and reading back one small block costs about 2 ms;
  // copying the camera frame into an ordinary canvas cost 7-9 ms per frame with spikes over 50 ms (measured), which was the lag.
  gl.bindFramebuffer(gl.FRAMEBUFFER, T.fm); gl.viewport(0, 0, MW, MH); gl.useProgram(P.m.p); bind(0, T.src);
  gl.uniform1i(P.m.u.uSrc, 0); gl.uniform2f(P.m.u.uSize, ew, eh); gl.uniform1f(P.m.u.uStep, Math.max(1, ew / Math.max(W, 1))); gl.drawArrays(gl.TRIANGLES, 0, 3);
  const b = auto.bufP = auto.bufP || new Uint8Array(MW * MH * 4); gl.readPixels(0, 0, MW, MH, gl.RGBA, gl.UNSIGNED_BYTE, b);
  const g = auto.bufG = auto.bufG || new Float32Array(GW * GH); let ysum = 0;
  for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) { const i = ((GH - 1 - y) * MW + x) * 4, v = 0.2126 * b[i] + 0.7152 * b[i + 1] + 0.0722 * b[i + 2]; g[y * GW + x] = v; ysum += lin(v); }
  if (now && auto.tPrev) { const f = 1000 / Math.max(1, now - auto.tPrev); auto.fps = auto.fps ? auto.fps + (f - auto.fps) * 0.1 : f; } auto.tPrev = now;
  auto.y = ysum / g.length; o.reset = true;
  if (auto.g) {
    const p = auto.g; let sxx = 0, sxy = 0, syy = 0, sxt = 0, syt = 0;
    for (let y = 1; y < GH - 1; y++) for (let x = 1; x < GW - 1; x++) { // falcon: Ix u + Iy v + It = 0, least squares over the frame
      const i = y * GW + x, ix = (p[i + 1] - p[i - 1] + g[i + 1] - g[i - 1]) / 4, iy = (p[i + GW] - p[i - GW] + g[i + GW] - g[i - GW]) / 4, it = g[i] - p[i];
      sxx += ix * ix; sxy += ix * iy; syy += iy * iy; sxt += ix * it; syt += iy * it;
    }
    const det = sxx * syy - sxy * sxy; let u = 0, v = 0;
    if (det > 1e-6) { u = (-sxt * syy + syt * sxy) / det; v = (-syt * sxx + sxt * sxy) / det; }
    o.u = u; o.v = v; o.reset = Math.hypot(u, v) > 5;                      // only a real swing of the camera starts over; small shakes are left to the per-pixel test
    const fx = u * W / GW + o.rx, fy = v * H / GH + o.ry; o.sx = Math.round(fx); o.sy = Math.round(fy); o.rx = fx - o.sx; o.ry = fy - o.sy; // whole pixels, remainder carried
    // owl §03c: grain per brightness level, from the frame-to-frame change in each sample.
    // each colour is read on its own and the largest wins. camera grain is mostly brightness grain, the same in red,
    // green and blue; reading the largest of the three as if they were independent came out near 57% of the truth
    // (simulation + test), so 1-4% of pixels a frame were wrongly taken for real change. per colour: root-mean-square
    // of the calmest 75% of the changes (movement only makes changes larger), / 0.6058 (that share of a normal curve),
    // / sqrt(2) (a difference of two frames). the calmest sample in each brightness band wins.
    const d = auto.bufD = auto.bufD || new Float32Array(256), q = auto.prev, best = [1e9, 1e9, 1e9, 1e9], keep = PN * PN * 3 >> 2;
    for (let pj = 0; pj < PY; pj++) for (let pi = 0; pi < PX; pi++) {
      let lev = 0, sg = 0;
      for (let ch = 0; ch < 3; ch++) { let ss = 0, left = keep; d.fill(0);                 // d counts how often each size of change occurs (0..255)
        for (let y = 0; y < PN; y++) for (let x = 0; x < PN; x++) { const i = ((GH + pj * PN + y) * MW + pi * PN + x) * 4; d[Math.abs(b[i + ch] - q[i + ch])]++; lev += KY[ch] * b[i + ch]; }
        for (let j = 0; j < 256 && left > 0; j++) { const c = Math.min(d[j], left); ss += c * j * j; left -= c; }
        sg = Math.max(sg, Math.sqrt(ss / keep) / (0.6058 * Math.SQRT2)); }
      lev /= PN * PN * 255;
      if (lev > 0.97 || (sg === 0 && lev > 0.9)) continue;                      // blown out: no grain to read there
      const bin = Math.min(3, Math.floor(lev * 4)); if (sg < best[bin]) best[bin] = sg;
    }
    for (let i = 0; i < 4; i++) if (best[i] < 1e9) { const v = Math.max(best[i], 0.3); o.sigB[i] += (v - o.sigB[i]) * (o.seen[i] ? (v < o.sigB[i] ? 0.5 : 0.04) : 1); o.seen[i] = 1; }
    for (let i = 0; i < 4; i++) if (!o.seen[i]) { let j = 1; while (j < 4 && !(o.seen[i - j] || o.seen[i + j])) j++; o.sigB[i] = o.seen[i - j] ? o.sigB[i - j] : o.seen[i + j] ? o.sigB[i + j] : o.sigB[i]; }
    const sorted = o.sigB.filter((_, i) => o.seen[i]).sort((x, y) => x - y); o.sigma = sorted.length ? sorted[sorted.length >> 1] : o.sigma;
    // adaptive observation: gather frames until grain is under 1/255, but never longer than about 0.6 s of real time.
    // once the count is full the mean keeps rolling with weight 1/n, which settles at grain^2/(2n-1), so n = (grain^2+1)/2
    // is enough; grain^2 gathered twice as long as needed.
    // a webcam in the dark often drops to ~10 frames a second; 32 of those is three seconds of lag. [assumption] 0.6 s
    o.nmax = Math.max(1, Math.min(32, Math.ceil((Math.max(...o.sigB) ** 2 + 1) / 2), Math.max(4, Math.round((auto.fps || 30) * 0.6))));
    // chameleon: attention per region from movement, detail (entropy) and centre; softmax
    const RX = 6, RY = 4, S = [], Yr = []; let mMax = 1e-6, hMax = 1e-6;
    for (let ry = 0; ry < RY; ry++) for (let rx = 0; rx < RX; rx++) {
      let m = 0, yl = 0, n = 0; const hist = new Float32Array(16);
      for (let y = ry * 13; y < ry * 13 + 13; y++) for (let x = rx * 16; x < rx * 16 + 16; x++) { const i = y * GW + x; m += Math.abs(g[i] - p[i]); yl += lin(g[i]); hist[Math.min(15, g[i] >> 4)]++; n++; }
      let H0 = 0; for (const c of hist) if (c) H0 -= c / n * Math.log2(c / n);
      const t = 1 - Math.hypot((rx + 0.5) / RX - 0.5, (ry + 0.5) / RY - 0.5) / 0.707;
      S.push([m / n, H0, t]); Yr.push(yl / n); mMax = Math.max(mMax, m / n); hMax = Math.max(hMax, H0);
    }
    let z = 0; const e = S.map(q => { const w = Math.exp((q[0] / mMax + q[1] / hMax + q[2]) / 0.5); z += w; return w; });
    const ya = e.reduce((acc, w, i) => acc + w / z * Yr[i], 0); auto.yAtt = auto.yAtt == null ? ya : auto.yAtt + (ya - auto.yAtt) * 0.05;   // attention moves slowly, so the light reading can't twitch
  } else { o.sx = o.sy = o.rx = o.ry = 0; }
  auto.bufG = auto.g; auto.g = g; auto.bufP = auto.prev; auto.prev = b; auto.ms = performance.now() - t0;  // swap buffers, no new memory per frame
}
function meter(now) {
  const set = track && track.getSettings ? track.getSettings() : {}, o = auto.obs;
  const y = auto.yAtt == null ? auto.y : 0.75 * auto.y + 0.25 * auto.yAtt;   // [assumption] mostly the whole frame, a quarter where attention goes
  auto.ySm = auto.ySm == null ? y : auto.ySm + (y - auto.ySm) * 0.3;
  let L;
  if (set.exposureTime && set.iso) { L = lightFromExposure(set.exposureTime / 10000, 1.8, set.iso); auto.how = "camera exposure"; } // [assumption] f/1.8
  else { // [assumption] no exposure data: a well-exposed, clean frame is read as a lit room (50 cd/m2);
         // a frame the camera couldn't brighten, or a grainy one (high gain), is read as darker.
    L = 50 * Math.min(1, auto.ySm / 0.18) * Math.min(1, (1.0 / Math.max(o.sigma, 0.3)) ** 2); auto.how = "the picture itself (rough)";
  }
  const zk = Math.max(-3, Math.min(4, Math.log10(Math.max(L, 1e-4))));
  // falcon: kalman filter on the light level. a big change is only believed after it has held for three readings
  // (about a second), so one odd reading can't flip the whole picture to a different look and back.
  auto.jump = Math.abs(zk - state.scene) > 0.8 ? auto.jump + 1 : 0;
  auto.kP += 0.03 * 0.03; if (auto.jump >= 3) { auto.kP += 1; auto.jump = 0; }
  const K = auto.kP / (auto.kP + 0.5 * 0.5); state.scene += K * (zk - state.scene); auto.kP *= 1 - K;
  const dt = auto.lastT ? Math.min(5, (now - auto.lastT) / 1000) : 0; auto.lastT = now; // your eyes' clock
  const Lc = 10 ** state.scene; auto.bright = Lc >= 50 ? true : Lc < 20 ? false : !!auto.bright;      // two thresholds, so it can't flicker at the edge
  if (auto.bright) state.mins *= Math.exp(-dt / 5); else state.mins = Math.min(40, state.mins + dt / 60);
  ui();
}
function frameStats(el, ew, eh) { // photos: mean brightness of the whole picture
  m2.drawImage(el, 0, 0, ew, eh, 0, 0, GW, GH);
  const a = m2.getImageData(0, 0, GW, GH).data; let y = 0;
  for (let i = 0; i < a.length; i += 4) y += 0.2126 * lin(a[i]) + 0.7152 * lin(a[i + 1]) + 0.0722 * lin(a[i + 2]);
  return { y: y / (GW * GH) };
}
function lightFromExposure(t, N, iso) { return 12.5 * N * N / (t * iso); } // light-meter equation, K = 12.5
function exif(buf) { // exposure time, f-number, iso from a jpeg
  try {
    const v = new DataView(buf); if (v.getUint16(0) !== 0xFFD8) return null;
    for (let o = 2; o < v.byteLength - 4;) {
      const mk = v.getUint16(o), len = v.getUint16(o + 2);
      if (mk === 0xFFE1 && v.getUint32(o + 4) === 0x45786966) {
        const t = o + 10, le = v.getUint16(t) === 0x4949, u16 = p => v.getUint16(p, le), u32 = p => v.getUint32(p, le), out = {};
        const ifd = (p, f) => { const n = u16(p); for (let i = 0; i < n; i++) f(u16(p + 2 + i * 12), p + 2 + i * 12); };
        let sub = 0; ifd(t + u32(t + 4), (tag, e) => { if (tag === 0x8769) sub = u32(e + 8); });
        if (!sub) return null;
        ifd(t + sub, (tag, e) => {
          const r = () => { const q = t + u32(e + 8); return u32(q) / u32(q + 4); };
          if (tag === 0x829A) out.t = r(); if (tag === 0x829D) out.N = r(); if (tag === 0x8827) out.iso = u16(e + 2) === 4 ? u32(e + 8) : u16(e + 8);
        });
        return out.t && out.N && out.iso ? out : null;
      }
      if ((mk & 0xFF00) !== 0xFF00) return null; o += 2 + len;
    }
  } catch (e) {}
  return null;
}

/* ---------- sources ---------- */
function show(on) { $("app").classList.toggle("has", on); $("save").disabled = !on; if (!on) $("read").textContent = ""; }
function stopCam() { $("app").classList.remove("mirror"); lastR = 0; paced = 0; if (burst) { const b = burst; burst = null; b.done(); } if (video) { video.srcObject && video.srcObject.getTracks().forEach(t => t.stop()); video = null; track = null; } auto.prev = null; auto.fps = 0; auto.tPrev = 0; auto.g = null; auto.yAtt = null; auto.vt = -1; auto.kP = 1; auto.jump = 0; auto.ySm = null; auto.obs.seen = [0, 0, 0, 0]; auto.obs.nmax = 1; auto.obs.reset = true; auto.lastT = 0; if (lock) { lock.release().catch(() => {}); lock = null; } }
async function openCam(quiet) {
  if (!ok) return;
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { say("this browser can't reach a camera here. open a photo with the picture button.", false); return; }
  try {
    stopCam(); wantCam = true; if (!src) say("allow the camera when your browser asks.");
    const st = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: facing }, width: { ideal: 1920 }, height: { ideal: 1080 }, frameRate: { ideal: 30 } }, audio: false });
    if (!wantCam || document.hidden) { st.getTracks().forEach(t => t.stop()); return; }
    const v = document.createElement("video"); v.playsInline = true; v.muted = true; v.srcObject = st; await v.play();
    video = v; track = st.getVideoTracks()[0];
    const fm = track.getSettings ? track.getSettings().facingMode : ""; $("app").classList.toggle("mirror", fm === "user");   // selfie preview is mirrored, the saved photo is not
    track.addEventListener("ended", () => { if (track && video === v) { stopCam(); src = null; show(false); wantCam = false; say("the camera stopped. plug it back in or pick it again.", true); } });
    try { cams = (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind === "videoinput").length; } catch (e) { cams = 0; }
    auto.rvfc = !!v.requestVideoFrameCallback; if (auto.rvfc) { const tick = () => { auto.fresh = true; if (video === v) v.requestVideoFrameCallback(tick); }; v.requestVideoFrameCallback(tick); } state.mins = 10; say(""); show(true); ui();
    try { lock = await navigator.wakeLock.request("screen"); } catch (e) {} // keep the screen on, like a camera app
  } catch (e) { wantCam = false; if (src) return; say(e && e.name === "NotAllowedError" ? "the camera is blocked. allow it for this site in your browser, then try again. or open a photo with the picture button." : "no camera answered. plug one in and try again, or open a photo with the picture button.", true); }
}
document.addEventListener("visibilitychange", () => { // camera off while the app is in the background, back on when it returns
  if (document.hidden) { if (video) { stopCam(); show(false); src = null; say("starting the camera…"); } } else if (wantCam && !video) openCam(true);
});
function loadImage(url, meta) {
  return new Promise((res, rej) => {
    const im = new Image();
    im.onload = () => {
      wantCam = false; stopCam(); const [w, h] = fit(im.naturalWidth, im.naturalHeight, Math.min(2560, gl.getParameter(gl.MAX_TEXTURE_SIZE)));
      const cv = document.createElement("canvas"); cv.width = w; cv.height = h; cv.getContext("2d").drawImage(im, 0, 0, w, h);
      resize(w, h); src = cv;
      if (auto.on) { // a photo: light from its exposure data when it has any; eyes assumed settled to the scene [assumption]
        let L; if (meta) { L = lightFromExposure(meta.t, meta.N, meta.iso); auto.how = "the photo's exposure data"; }
        else { L = 50 * Math.min(1, frameStats(cv, w, h).y / 0.18); auto.how = "the picture itself (rough)"; }
        state.scene = Math.max(-3, Math.min(4, Math.log10(Math.max(L, 1e-4)))); state.mins = 30;
      }
      show(true); ui(); res();
    };
    im.onerror = () => { say("that file didn't open as a picture."); rej(new Error("image")); };
    im.src = url;
  });
}
function exifBlock(desc) { // a small record written into the saved jpeg: when, with what, and how it was made
  const d = new Date(), p = n => String(n).padStart(2, "0"), enc = new TextEncoder();
  const when = `${d.getFullYear()}:${p(d.getMonth() + 1)}:${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`;
  const tags = [[0x010E, desc], [0x0131, "literally nothing " + VERSION], [0x0132, when]].map(([t, v]) => [t, enc.encode(v.replace(/[^\x20-\x7e]/g, "?") + "\0")]);
  const dataOff = 8 + 2 + tags.length * 12 + 4, size = dataOff + tags.reduce((n, t) => n + t[1].length, 0);
  const buf = new Uint8Array(10 + size), v = new DataView(buf.buffer); let o = 0, dp = dataOff;
  v.setUint16(0, 0xFFE1); v.setUint16(2, size + 8); buf.set(enc.encode("Exif\0\0"), 4); const T0 = 10;
  buf.set([0x4D, 0x4D, 0, 0x2A], T0); v.setUint32(T0 + 4, 8); v.setUint16(T0 + 8, tags.length); o = T0 + 10;
  for (const [t, bytes] of tags) { v.setUint16(o, t); v.setUint16(o + 2, 2); v.setUint32(o + 4, bytes.length); v.setUint32(o + 8, dp); buf.set(bytes, T0 + dp); dp += bytes.length; o += 12; }
  return buf;
}
function record() { const s = state; return `eye-model view. light read as ${lightWord(s.scene)} (${(10 ** s.scene).toPrecision(2)} cd/m2, from ${auto.how || "unknown"}); ` +
  `${Math.round(s.mins)} min in the dark; ${video && auto.obs.nmax > 1 ? auto.obs.nmax + " frames averaged" : "single frame"}; observer age ${s.age}; nothing generated or added.`; }
async function save(clean) {
  if (!src || !ok || saving) return;
  saving = true; $("app").classList.add("snap"); setTimeout(() => $("app").classList.remove("snap"), 90);
  const keep = state.split, live = src === video; let still = null, how = "frame";
  state.split = 0;                                        // the photo is always the eye view, whatever is on screen
  // bright, clean scene: ask the camera for its full-size photo.
  if (live && (clean === true || auto.obs.nmax <= 2) && window.ImageCapture && track) {
    try { const shot = await Promise.race([new ImageCapture(track).takePhoto(), new Promise((_, no) => setTimeout(no, 1500))]);   // never let a slow camera hold the shutter
      const bmp = await createImageBitmap(shot); if (bmp.width * bmp.height > W * H * 1.2) still = bmp; } catch (e) {}
  }
  if (still) {
    const [w, h] = fit(still.width, still.height, Math.min(4096, gl.getParameter(gl.MAX_TEXTURE_SIZE)));
    const cv = document.createElement("canvas"); cv.width = w; cv.height = h; cv.getContext("2d").drawImage(still, 0, 0, w, h);
    const hold = src; src = cv; resize(w, h); T.fresh = true; render(true); src = hold; how = "photo";
  } else if (live && video && Math.max(video.videoWidth, video.videoHeight) > Math.max(W, H) * 1.1) {
    // dim, grainy scene on a phone that runs the live view small: gather a short burst at the camera's full
    // video size, averaged the same way, so the photo is not stuck at the small live size.
    await new Promise(done => { burst = { left: Math.max(2, Math.min(8, auto.obs.nmax)) + 1, done }; T.fresh = true; setTimeout(() => { if (burst) { burst = null; done(); } }, 4000); });
    how = "burst";
  } else render();
  lastSave = { how, w: canvas.width, h: canvas.height };
  const blob = await new Promise(r => canvas.toBlob(r, "image/jpeg", 0.95));
  state.split = keep; dirty = true; if (still) T.fresh = true; saving = false;   // back to the live picture on the next frame
  if (!blob) return;
  const d = new Date(), p = n => String(n).padStart(2, "0");
  const name = `literally-nothing-${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}-${p(d.getHours())}${p(d.getMinutes())}${p(d.getSeconds())}.jpg`;
  const raw = new Uint8Array(await blob.arrayBuffer()), b = new Blob([raw.subarray(0, 2), exifBlock(record()), raw.subarray(2)], { type: "image/jpeg" });
  const coarse = window.matchMedia && matchMedia("(pointer:coarse)").matches; // phones: hand it to the share sheet so it can go to photos
  try { const fl = new File([b], name, { type: "image/jpeg" }); if (coarse && navigator.canShare && navigator.canShare({ files: [fl] })) { await navigator.share({ files: [fl] }); return; } } catch (e) { if (e && e.name === "AbortError") return; }
  const a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = name;
  document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}

/* ---------- the only controls: which view, and save ---------- */
function lightWord(v) { return v < -2 ? "starlight" : v < -0.7 ? "moonlight" : v < 0.7 ? "dusk" : v < 2.4 ? "a lit room" : v < 3.3 ? "an overcast day" : "sunlight"; }
let lastRead = "", saving = false;
function ui() {
  const s = state, L = 10 ** s.scene;
  const col = L >= 5 ? "full colour" : L > 0.02 ? "colour fading" : "mostly grey";
  const rod = L >= 5 ? "" : ` · eyes ${Math.round(Eye.rod(s.mins) * 10) * 10}% used to the dark`;
  const acc = video && auto.obs.nmax > 1 ? " · smoothing out camera grain" : "";
  const txt = src ? `light: <b>${lightWord(s.scene)}</b> · ${col}${rod}${acc}` : "";
  if (txt !== lastRead) { lastRead = txt; $("read").innerHTML = txt;      // only speak when the words change
    canvas.setAttribute("aria-label", src ? `${video ? "live camera" : "photo"}, shown the way eyes would see it. light: ${lightWord(s.scene)}, ${col}.` : "camera view, nothing showing yet"); }
  $("read").title = auto.how ? "light read from " + auto.how : "";
  const mid = s.split > 0 && s.split < 1; $("app").classList.toggle("split", mid);
  document.querySelectorAll("[data-view]").forEach(b => { const v = +b.dataset.view; b.setAttribute("aria-pressed", String(v === 0.5 ? mid : v === s.split)); });
  for (const [id, t] of [["flip", video ? "switch camera" : "back to the camera"], ["save", video ? "take the photo" : "save this photo"]]) { $(id).setAttribute("aria-label", t); $(id).title = t; }
  if (mid && W) { const vr = $("tagL").parentNode.getBoundingClientRect(), r = canvas.getBoundingClientRect(), k = Math.min(r.width / W, r.height / H), x = r.left - vr.left + (r.width - W * k) / 2 + s.split * W * k;
    $("tagL").style.right = (vr.width - x + 10) + "px"; $("tagR").style.left = (x + 10) + "px"; }   // a name on each side of the line
  $("flip").hidden = !!video && cams < 2;                                  // one camera: nothing to switch to
  dirty = true;
}
// drag the line in side by side (#39)
let drag = false;
const dragTo = e => { const r = canvas.getBoundingClientRect(), k = Math.min(r.width / W, r.height / H), iw = W * k, x0 = r.left + (r.width - iw) / 2;
  let f = (e.clientX - x0) / iw; state.split = Math.max(0.02, Math.min(0.98, f)); ui(); };
canvas.addEventListener("pointerdown", e => { if (state.split > 0 && state.split < 1) { drag = true; canvas.setPointerCapture(e.pointerId); dragTo(e); } });
canvas.addEventListener("pointermove", e => { if (drag) dragTo(e); });
addEventListener("resize", () => ui());
canvas.addEventListener("pointerup", () => { drag = false; }); canvas.addEventListener("pointercancel", () => { drag = false; });
document.querySelectorAll("[data-view]").forEach(b => b.addEventListener("click", () => { state.split = +b.dataset.view; ui(); }));
$("bcam").addEventListener("click", () => openCam());
$("flip").addEventListener("click", () => { if (video) facing = facing === "environment" ? "user" : "environment"; openCam(); });
const pick = () => $("file").click(); $("again2").addEventListener("click", pick);
document.addEventListener("keydown", e => { // laptop: the keyboard runs the camera
  if (e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
  const k = e.key.toLowerCase(), onBtn = e.target.closest && e.target.closest("button");
  if (k === " " || (k === "enter" && !onBtn)) { e.preventDefault(); save(); }
  else if (k === "f") $("flip").click(); else if (k === "o") pick();
  else if (k === "1" || k === "2" || k === "3") { state.split = [0, 0.5, 1][+k - 1]; ui(); }
});
$("file").addEventListener("change", async e => {
  const fl = e.target.files[0]; e.target.value = ""; if (!fl) return;
  const meta = exif(await fl.slice(0, 262144).arrayBuffer()), u = URL.createObjectURL(fl);
  loadImage(u, meta).catch(() => {}).finally(() => URL.revokeObjectURL(u));
});
$("save").addEventListener("click", () => save());

try { init(); } catch (e) { say(e.message); }
ui(); requestAnimationFrame(loop);
$("mark").title = "version " + VERSION;
if (location.protocol === "file:" || location.hostname === "127.0.0.1" || location.hostname === "localhost") window.LN = { state, auto, ui, loadImage, render, Eye, exif, save, gl, meter, get cap() { return cap; }, set cap(v) { cap = v; }, get lastSave() { return lastSave; } };   // test handle: local only, never on the live site
if (!ok) {} else if (location.protocol === "file:") say("open this over https to use the camera. the picture button opens a photo.");
else { // opened like an app: go straight to the camera, and keep working offline
  if (ok) openCam(true);
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
}
