#version 330
const float TAU=6.283185307179586;
//! hash: integer hashes and float wrappers for lattice ids.
//! Naming: hashNM returns N floats from M inputs (hash12 = 1 output, 2 inputs). Outputs are in [0,1).
//! The float wrappers hash INTEGER-VALUED inputs (cell ids, pixel coords, frame numbers). Fractional parts
//! are dropped. That is deliberate: negative float -> uint is undefined in GLSL, and round() can return -0.0,
//! which has different bits from 0.0. Converting through int avoids both. To hash a continuous value, scale it first.
//! Do not use fract(sin(dot(p, k)) * 43758.5453): its result changes across GPUs and degrades at large inputs.
//! Integer mixers are from Jarzynski and Olano, "Hash Functions for GPU Rendering" (JCGT 2020): pcg3d and pcg4d sit
//! on that study's quality/speed frontier, and 32-bit integer math is bit-exact on every GPU, unlike sin().

/// PCG-style 1D integer hash.
/// @use seeding, per-instance randomness, building other hashes
/// @see https://jcgt.org/published/0009/03/02/
uint pcgHash(uint v) {
    uint state = v * 747796405u + 2891336453u;
    uint word = ((state >> ((state >> 28u) + 4u)) ^ state) * 277803737u;
    return (word >> 22u) ^ word;
}

/// 3D integer hash, three decorrelated outputs.
/// @use 3D cell ids, voxel jitter, (pixel, frame) noise
/// @see https://jcgt.org/published/0009/03/02/
uvec3 pcg3d(uvec3 v) {
    v = v * 1664525u + 1013904223u;
    v.x += v.y * v.z;
    v.y += v.z * v.x;
    v.z += v.x * v.y;
    v ^= v >> 16u;
    v.x += v.y * v.z;
    v.y += v.z * v.x;
    v.z += v.x * v.y;
    return v;
}

/// 4D integer hash, four decorrelated outputs (0 BigCrush failures in the JCGT study).
/// @use (pixel.x, pixel.y, frame, sample) streams for stochastic sampling, 4D cell ids
/// @see https://jcgt.org/published/0009/03/02/
uvec4 pcg4d(uvec4 v) {
    v = v * 1664525u + 1013904223u;
    v.x += v.y * v.w;
    v.y += v.z * v.x;
    v.z += v.x * v.y;
    v.w += v.y * v.z;
    v ^= v >> 16u;
    v.x += v.y * v.w;
    v.y += v.z * v.x;
    v.z += v.x * v.y;
    v.w += v.y * v.z;
    return v;
}

/// Map a uint to [0,1) using the top 24 bits, so the result can never round up to 1.0.
float uintToUnit(uint h) { return float(h >> 8u) * (1.0 / 16777216.0); }
vec2 uintToUnit(uvec2 h) { return vec2(h >> 8u) * (1.0 / 16777216.0); }
vec3 uintToUnit(uvec3 h) { return vec3(h >> 8u) * (1.0 / 16777216.0); }
vec4 uintToUnit(uvec4 h) { return vec4(h >> 8u) * (1.0 / 16777216.0); }

/// Random float in [0,1) for an integer-valued input.
/// @use per-cell randomness, stable random per instance id
/// @range [0,1)
float hash11(float p) { return uintToUnit(pcgHash(uint(int(floor(p))))); }

/// Random float in [0,1) for an integer-valued 2D input.
/// @use per-cell variation (color, height, rotation), sparse spots, star fields
/// @range [0,1)
float hash12(vec2 p) {
    uvec2 q = uvec2(ivec2(floor(p)));
    return uintToUnit(pcgHash(q.x + pcgHash(q.y)));
}

/// Random float in [0,1) for an integer-valued 3D input.
/// @use per-voxel randomness, per-pixel-per-frame noise via hash13(vec3(fragCoord, iFrame))
/// @range [0,1)
float hash13(vec3 p) {
    uvec3 q = uvec3(ivec3(floor(p)));
    return uintToUnit(pcgHash(q.x + pcgHash(q.y + pcgHash(q.z))));
}

/// Random vec2 in [0,1)^2 for an integer-valued 2D input.
/// @use Voronoi feature points, 2D jitter, random gradients
/// @range [0,1)^2
vec2 hash22(vec2 p) {
    ivec2 q = ivec2(floor(p));
    return uintToUnit(pcg3d(uvec3(q.x, q.y, 0x2545u))).xy;
}

/// Random vec3 in [0,1)^3 for an integer-valued 3D input.
/// @use 3D Voronoi points, random colors per cell, random directions
/// @range [0,1)^3
vec3 hash33(vec3 p) { return uintToUnit(pcg3d(uvec3(ivec3(floor(p))))); }

/// Random vec4 in [0,1)^4 for an integer-valued 4D input.
/// @use per-pixel, per-frame, per-sample random numbers: hash44(vec4(fragCoord, iFrame, sampleIndex))
/// @range [0,1)^4
vec4 hash44(vec4 p) { return uintToUnit(pcg4d(uvec4(ivec4(floor(p))))); }

/// Random vec3 in [0,1)^3 for an integer-valued 2D input.
/// @use per-tile random color, per-cell (offset, rotation, scale) triples
/// @range [0,1)^3
vec3 hash32(vec2 p) {
    ivec2 q = ivec2(floor(p));
    return uintToUnit(pcg3d(uvec3(q.x, q.y, 0x9E37u)));
}

vec2 quinticFade(vec2 f) { return f * f * f * (f * (f * 6.0 - 15.0) + 10.0); }
vec2 latticeGradient(vec2 cell) {
    float a = TAU * hash12(cell);
    return vec2(cos(a), sin(a));
}

//! color: transfer functions, perceptual color (Oklab / OkLCh), palettes, luminance, blackbody light colors.
//! Light, shade and mix in LINEAR color. Picked hex colors, cosine palettes and Shadertoy textures are sRGB-encoded,
//! so decode them with srgbToLinear before lighting. Encode once at the very end with linearToSrgb.

/// Exact sRGB decode (EOTF): encoded [0,1] -> linear.
/// @use decoding picked colors, palettes used as albedo, and texture samples
vec3 srgbToLinear(vec3 c) {
    c = max(c, 0.0);
    return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
}

/// Exact sRGB encode (OETF): linear -> display [0,1]. Apply exactly once, after tonemapping.
/// pow(c, 1/2.2) is visibly wrong near black (0.001 encodes to 0.013 here vs 0.043 with 2.2).
/// @use final output
vec3 linearToSrgb(vec3 c) {
    c = max(c, 0.0);
    return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
}

/// Relative luminance of linear Rec.709 / sRGB color.
/// @use desaturation, brightness masks, luminance-based effects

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

Surface surface(vec2 p){
    vec2 q=p+.027*drift(p,6.);
    Cell c=vor(q,9.,1.);
    float mound=1.-ss(.16,.73,c.r);
    float f=fb(q,6.)+.41*fb(q,23.);
    float bed=ss(-.255,.205,.77*f+.54*mound-.16);
    float flecks=fb(p,94.);
    float tips=0.;
    for(int i=0;i<3;i++){
        Cell bud=vor(p+vec2(.169,.387)*float(i),132.,.96);
        float t=bud.seed*TAU;
        vec2 v=mat2(cos(t),sin(t),-sin(t),cos(t))*bud.offset;
        float b=gauss(v*vec2(6.8,2.4))*(.69+.47*bud.seed);
        tips=max(tips,b);
    }
    float fresh=ss(-.09,.491,f+.52*flecks+.23*tips);
    vec3 under=ink(vec3(.08,.074,.035),vec3(.326,.342,.097),.21+.75*flecks+.36*tips);
    vec3 growth=ink(vec3(.157,.229,.045),vec3(.622,.698,.175),.115+.48*fresh+.22*flecks+.29*tips);
    vec3 pigment=ink(under,growth,bed);
    return Surface(pigment*(.88+.38*local+.153*sand+.15*tips),.165+.34*bed+.127*mound+.123*f+.109*flecks+.096*tips+.017*sand+.033*pores,.723+.14*flecks-.17*tips+.092*sand,0.);
}

void main(){
  vec2 uv=gl_FragCoord.xy/widthPx;
  beginSurface(uv);
  Surface m=surface(uv);
  outputMaterial(m);
}