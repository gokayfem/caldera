// Native texture bake, full-screen triangle. The first stored row corresponds to v=0 at the bottom.
uniform sampler2D patchRGB;
uniform vec3 measured;
uniform float widthPx;
layout(location=0) out vec4 signalA;
layout(location=1) out vec4 signalB;
struct Surface { vec3 tint; float level; float rough; float metal; };
float sat(float v){return clamp(v,0.,1.);}
float ss(float a,float b,float v){return smoothstep(a,b,v);}
float sq(float x){return x*x;}
float bell(float v){return exp(-v*v);}
float gauss(vec2 p){return exp(-dot(p,p));}
float rectDist(vec2 v,vec2 r,float b){
    vec2 d=abs(v)-r+b;
    return length(max(d,vec2(0.)))+min(0.,max(d.x,d.y))-b;
}
// A wrapped gradient lattice on the unit torus. Use integer frequencies.
float pn(vec2 uv,vec2 f){
    vec2 q=uv*f, i=floor(q), s=fract(q),u=quinticFade(s);
    vec2 ex=vec2(1.,0.),ey=ex.yx;
    float a=dot(latticeGradient(mod(i,f)),s);
    float b=dot(latticeGradient(mod(i+ex,f)),s-ex);
    float c=dot(latticeGradient(mod(i+ey,f)),s-ey);
    float d=dot(latticeGradient(mod(i+1.,f)),s-1.);
    return mix(mix(a,b,u.x),mix(c,d,u.x),u.y)*1.57;
}
float pn(vec2 uv,float f){return pn(uv,vec2(f));}
float fb(vec2 u,vec2 f){
    return pn(u,f)*.565+pn(u+.41,f*2.)*.275+pn(u+.09,f*4.)*.147+pn(u+.83,f*8.)*.084+pn(u+.33,f*16.)*.048;
}
float fb(vec2 u,float f){return fb(u,vec2(f));}
vec2 drift(vec2 p,float f){return vec2(fb(p,f),fb(p+.475,f));}
struct Cell {float r; float edge; float seed; vec2 offset;};
Cell vor(vec2 p,vec2 period,float jitter){
    vec2 z=p*period, ip=floor(z),fp=fract(z);
    float a=10.,b=11.,tag=0.;vec2 v=vec2(0.);
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
        vec2 l=vec2(i,j);
        vec3 t=hash32(mod(ip+l,period));
        vec2 d=fp-l-.5-(t.xy-.5)*jitter;
        float w=dot(d,d);
        if(w<a){b=a;a=w;tag=t.z;v=d;}else b=min(b,w);
    }
    a=sqrt(a);
    return Cell(a,sqrt(b)-a,tag,v);
}
Cell vor(vec2 p,float period,float jitter){return vor(p,vec2(period),jitter);}
float grit(vec2 p){return hash12(mod(floor(p*2048.),2048.))-.5;}
// Surface color controls are picked in sRGB, then mixed in linear light.
vec3 ink(vec3 a,vec3 b,float m){
    return linearToSrgb(mix(srgbToLinear(a),srgbToLinear(b),sat(m)));
}
// Read a continuous local band from the photographed patch. The opposed layouts
// fade into one another at their edges to avoid carrying a hard crop boundary.
vec3 response(vec2 v){
    vec2 q=fract(v);
    vec3 realTexel=textureLod(patchRGB,q,0.).rgb;
    vec3 ground=textureLod(patchRGB,q,3.55).rgb;
    return clamp((realTexel-ground)/(.09+ground),vec3(-.38),vec3(.38));
}
vec3 focus(vec2 p){
    vec2 v=fract(p),w=.5-.5*cos(TAU*v);
    return mix(mix(response(v+.5),response(v+vec2(0.,.5)),w.x),
               mix(response(v+vec2(.5,0.)),response(v),w.x),w.y);
}
vec3 local;float pores;float sand;
void beginSurface(vec2 p){
    local=focus(p)*.67+focus(p*2.+.23)*.24+focus(p*4.+.721)*.15;
    pores=dot(local,vec3(.3,.55,.15));
    sand=grit(p)*.64+pn(p,512.)*.36;
}
void outputMaterial(Surface m){
    vec3 pigment=clamp(m.tint,vec3(.001),vec3(1.));
    signalA=vec4(pigment,clamp(m.rough,.028,1.));
    signalB=vec4(sat(m.level),sat(m.metal),0.,1.);
}
