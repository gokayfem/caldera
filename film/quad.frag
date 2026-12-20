#version 330
in vec2 uv;
out vec4 frag;
uniform sampler2D picture;
uniform vec4 source,tint;
uniform int mode;
uniform float feather;
void main(){
    vec4 col=tint;
    if(mode==1){
        vec2 p=source.xy+uv*source.zw;
        col.rgb*=texture(picture,p).rgb;
    }
    if(mode==2) col.a*=texture(picture,uv).r;
    if(mode==3) col.a*=1.-smoothstep(.90,1.,length(uv*2.-1.));
    if(mode==4){
        vec2 a=uv-vec2(.73,.601);
        vec3 c=mix(vec3(.037,.043,.047),vec3(.106,.119,.123),smoothstep(.24,1.07,uv.y));
        c+=vec3(.246,.237,.216)*exp(-dot(a*a,vec2(7.,4.6)));
        c*=1.-.58*exp(-dot((a-vec2(-.25,.0))*(a-vec2(-.25,.0)),vec2(19.,2.)));
        col.rgb*=c;
    }
    if(mode==5)col.a*=exp(-dot(uv-.5,uv-.5)*14.);
    if(mode==6){
        vec2 d=uv-.5;
        col.a*=smoothstep(.075,.42,dot(d,d));
    }
    if(mode==7)col.a*=smoothstep(.895,.91,length(uv*2.-1.))*(1.-smoothstep(.952,1.,length(uv*2.-1.)));
    if(feather>0.)col.a*=smoothstep(0.,feather,min(uv.x,1.-uv.x))*smoothstep(0.,feather,min(uv.y,1.-uv.y));
    frag=col;
}
