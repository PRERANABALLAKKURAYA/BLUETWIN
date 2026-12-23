export const oceanVert = /* glsl */ `
#define tan tgt
uniform float uTime; varying vec3 vPos; varying vec3 vNrm; varying float vH;
void wave(vec2 p, vec2 dir, float steep, float wl, float spd, inout vec3 off, inout vec3 tan, inout vec3 bin){
  float k=6.28318/wl; vec2 d=normalize(dir); float f=k*dot(d,p)-spd*uTime; float a=steep/k;
  float s=sin(f), c=cos(f);
  off+=vec3(d.x*a*c, a*s, d.y*a*c);
  tan+=vec3(-d.x*d.x*steep*s, d.x*steep*c, -d.x*d.y*steep*s);
  bin+=vec3(-d.x*d.y*steep*s, d.y*steep*c, -d.y*d.y*steep*s);
}
void main(){
  vec3 p=position; vec3 off=vec3(0.); vec3 tan=vec3(1.,0.,0.); vec3 bin=vec3(0.,0.,1.);
  wave(p.xz, vec2(1.,.35), .20, 60., 2.4, off,tan,bin);
  wave(p.xz, vec2(.7,1.), .17, 33., 1.8, off,tan,bin);
  wave(p.xz, vec2(-.3,1.), .14, 17., 1.3, off,tan,bin);
  wave(p.xz, vec2(.9,-.5), .10, 9., 1.0, off,tan,bin);
  wave(p.xz, vec2(-.8,.6), .07, 4.5, .8, off,tan,bin);
  p+=off; vH=off.y; vPos=p; vNrm=normalize(cross(bin,tan));
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
const SKY = `
vec3 sky(vec3 d, vec3 sun){
  float h=clamp(d.y,0.,1.);
  vec3 hor=vec3(.55,.68,.78), mid=vec3(.10,.30,.50), top=vec3(.01,.06,.16);
  vec3 c=mix(hor,mid,smoothstep(0.,.18,h)); c=mix(c,top,smoothstep(.12,.8,h));
  float s=max(dot(d,sun),0.);
  return c+vec3(1.,.78,.5)*pow(s,6.)*.35+vec3(1.,.9,.75)*pow(s,400.)*3.;
}`;
export const oceanFrag = /* glsl */ `
precision highp float;
uniform float uTime; uniform vec3 uSun; uniform vec3 uCam;
varying vec3 vPos; varying vec3 vNrm; varying float vH;
${SKY}
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
void main(){
  vec3 V=normalize(uCam-vPos); float dist=length(uCam-vPos); vec2 q=vPos.xz; float t=uTime;
  vec2 g=vec2(noise(q*.9+vec2(t*.5,t*.3))-noise(q*.9+vec2(-t*.2,t*.4)+7.), noise(q*1.7+vec2(-t*.4,t*.6)+3.)-noise(q*1.7+vec2(t*.3,-t*.5)+11.));
  vec3 N=normalize(vNrm+vec3(g.x,0.,g.y)*.22/(1.+dist*.02));
  float fres=.02+.98*pow(1.-clamp(dot(N,V),0.,1.),5.);
  vec3 R=reflect(-V,N); R.y=abs(R.y);
  vec3 deep=vec3(.005,.045,.10), shallow=vec3(.02,.30,.38);
  float sss=smoothstep(-.4,1.2,vH)*.9+pow(max(dot(N,normalize(uSun+vec3(0.,.3,0.))),0.),2.)*.2;
  vec3 col=mix(mix(deep,shallow,clamp(sss*.55,0.,1.)),sky(R,uSun),fres);
  col+=vec3(1.,.88,.7)*pow(max(dot(N,normalize(uSun+V)),0.),260.)*2.2;
  float crest=smoothstep(.95,1.5,vH+noise(q*2.+t*.4)*.35);
  float lace=smoothstep(.45,.8,noise(q*3.5+vec2(t*.2,-t*.3)));
  col=mix(col,vec3(.82,.93,.97),crest*lace*.75/(1.+dist*.02));
  col=mix(col,vec3(.46,.62,.74)*.75,clamp(1.-exp(-dist*.0042),0.,1.)*.9);
  gl_FragColor=vec4(pow(col,vec3(.92)),1.);
}`;
export const domeVert = `varying vec3 vD; void main(){vD=normalize(position); gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.);}`;
export const domeFrag = `precision highp float; uniform vec3 uSun; varying vec3 vD; ${SKY} void main(){ gl_FragColor=vec4(sky(normalize(vD),uSun),1.); }`;
