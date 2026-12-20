#version 330
uniform sampler2D field;
uniform float amplitude;
uniform float pixels;
out vec4 surface;
float h(vec2 p){return textureLod(field,p,0.).r;}
void main(){
    vec2 st=gl_FragCoord.xy/pixels;
    vec2 dx=vec2(1.,0.)/pixels,dy=dx.yx;
    float height=h(st);
    vec2 d1=.5*vec2(h(st+dx)-h(st-dx),h(st+dy)-h(st-dy));
    vec2 d2=.25*vec2(h(st+dx*2.)-h(st-dx*2.),h(st+dy*2.)-h(st-dy*2.));
    vec3 n=normalize(vec3(-mix(d1,d2,.13)*pixels*amplitude,1.));
    float occ=0.;
    for(int k=0;k<8;k++){
        float a=6.283185307*float(k)/8.;
        vec2 dir=vec2(cos(a),sin(a));
        float horizon=0.;
        for(int j=0;j<6;j++){
            float f=exp2(float(j)) * 2.0;
            float y=textureLod(field,st+dir*f/pixels,max(float(j)-.8,0.)).r;
            horizon=max(horizon,(y-height)*pixels*amplitude/f);
        }
        occ+=horizon/sqrt(1.+horizon*horizon);
    }
    surface=vec4(n*.5+.5,clamp(1.-occ/8.,0.,1.));
}
