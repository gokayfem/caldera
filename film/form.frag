#version 330
in vec3 position;
in vec3 normal;
in vec2 texcoord;
out vec4 result;
uniform float azimuth,lightYaw,coat,sheen,passX;
uniform int channel;
uniform sampler2D albedo,normalMap,roughMap,metalMap,aoMap,heightMap;
const float PI=3.14159265;
float sat(float n){return clamp(n,0.,1.);}
float sq(float n){return n*n;}
vec3 lin(vec3 x){return pow(max(x,vec3(.0)),vec3(2.22));}
vec3 ach(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
vec3 mapDisplay(vec3 v){return pow(ach(max(v*.69,vec3(0.))),vec3(.4545));}
mat3 frame(vec3 n){
    vec3 dx=dFdx(position),dy=dFdy(position);
    vec2 x=dFdx(texcoord),y=dFdy(texcoord);
    vec3 t=dx*y.y-dy*x.y,b=dy*x.x-dx*y.x;
    float s=sign(x.x*y.y-x.y*y.x);
    t=normalize(t-n*dot(n,t));
    b=normalize(b-n*dot(n,b)-t*dot(t,b));
    return mat3(t*s,b*s,n);
}
// Analytic reflection of rectangular softboxes, with a fitted lobe for roughness.
vec3 boxLight(vec3 at,vec2 size,vec3 radiance,vec3 n,vec3 v,vec3 diffuse,vec3 f0,float rough){
    vec3 light=at-position;
    vec3 l=normalize(light);
    vec3 right=normalize(cross(normalize(at),vec3(0.,0.,1.)));
    vec3 up=normalize(cross(right,l));
    right=normalize(cross(l,up));
    float rr=rough*rough;
    float ndl=max(dot(n,l),.0);
    vec3 r=reflect(-v,n);
    float axis=max(dot(r,l),.001);
    vec2 loc=vec2(dot(r,right),dot(r,up))/axis;
    vec2 w=size/length(light);
    vec2 m=max(abs(loc)-w,vec2(.0));
    float bl=.008+rr*.63;
    vec2 edge=(abs(loc)-w)/bl;
    vec2 f=.5-.5*edge/sqrt(1.+edge*edge);
    float response=f.x*f.y;
    float ndv=sat(dot(n,v));
    vec3 F=f0+(1.-f0)*pow(1.-ndv,5.);
    float area=4.*w.x*w.y;
    float broad=max(.001,dot(r,l));
    float weight=area/(area+3.7*bl*bl);
    vec3 spec=F*response*weight*(1.-.38*rough);
    float cc=.0;
    if(coat>.0){
        float h=length(m);
        cc=coat*(.043+.58*pow(1.-ndv,5.))*exp(-h*19.);
    }
    vec3 lambert=diffuse*ndl*area/(PI+area);
    return radiance*(lambert+spec+vec3(cc));
}
void main(){
    vec3 eye=vec3(sin(azimuth)*7.3,-cos(azimuth)*7.3,3.58);
    vec3 v=normalize(eye-position),gn=normalize(normal);
    vec3 tanN=normalize(texture(normalMap,texcoord).rgb*2.-1.);
    vec3 n=normalize(frame(gn)*tanN);
    if(dot(n,v)<0.)n=normalize(n+v*(-dot(n,v)+.01));
    vec3 color=texture(albedo,texcoord).rgb;
    float metal=texture(metalMap,texcoord).r,rough=texture(roughMap,texcoord).r;
    float cavity=texture(aoMap,texcoord).r,h=texture(heightMap,texcoord).r;
    vec3 pigment=lin(color);
    vec3 diff=pigment*(1.-metal)*.962,f0=mix(vec3(.04),pigment,metal);
    mat3 rot=mat3(cos(lightYaw),sin(lightYaw),0.,-sin(lightYaw),cos(lightYaw),0.,0.,0.,1.);
    vec3 col=diff*mix(vec3(.178,.145,.12),vec3(.245,.286,.34),.5*n.z+.5)+f0*vec3(.09,.083,.076);
    col+=boxLight(rot*vec3(-3.7,-3.,5.3),vec2(1.73,2.18),vec3(8.1,7.26,6.15),n,v,diff,f0,rough);
    col+=boxLight(rot*vec3(2.9,1.74,3.1),vec2(.56,2.06),vec3(6.95,8.84,10.32),n,v,diff,f0,rough);
    col+=boxLight(rot*vec3(.1,2.13,5.73),vec2(1.83,.633),vec3(3.7,4.33,4.79),n,v,diff,f0,rough);
    col+=boxLight(rot*vec3(-3.,2.4,2.4),vec2(.324,1.73),vec3(9.31,6.89,5.25),n,v,diff,f0,rough);
    col+=boxLight(rot*vec3(3.51,-4.6,2.46),vec2(1.53,1.763),vec3(1.47,1.63,1.73),n,v,diff,f0,rough);
    vec3 bounce=reflect(-v,n);
    float card=exp(-sq((bounce.z+.52)*4.5))*(.4+.6*exp(-sq((bounce.x-.24)*2.)));
    col+=metal*f0*(.44*card+.169*smoothstep(-.4,.75,n.x));
    col+=metal*boxLight(rot*vec3(1.25,-4.52,1.28),vec2(.62,1.33),vec3(1.8,1.51,1.26),n,v,diff,f0,rough);
    float groove=sat(dot(gn,normalize(position-vec3(0.,0.,1.219))));
    float base=1.-smoothstep(.348,.353,position.z);
    float floorOcc=smoothstep(.025,.32,position.z);
    float heel=smoothstep(.37,.75,length(position.xy));
    float occ=mix(.397+.603*groove,.51+.49*heel,base)*(.43+.57*floorOcc);
    occ*=mix(.49,1.,smoothstep(.29,.55,position.z)+base*.66);
    col+=sheen*pow(1.-sat(dot(gn,v)),3.)*vec3(.42,.38,.29);
    col*=occ*mix(.61,1.,cavity);
    vec3 rgb=mapDisplay(col);
    if(channel>0){
        vec3 raw=color;
        if(channel==2)raw=tanN*.5+.5;
        if(channel==3)raw=vec3(rough);
        if(channel==4)raw=vec3(h);
        rgb=mix(rgb,raw*(.75+.25*sat(dot(v,gn))),smoothstep(passX-3.,passX+3.,gl_FragCoord.x));
    }
    result=vec4(rgb,1.);
}
