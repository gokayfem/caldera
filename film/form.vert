#version 330
in vec3 P;
in vec3 N;
in vec2 T;
out vec3 position;
out vec3 normal;
out vec2 texcoord;
uniform sampler2D heightMap;
uniform float relief;
uniform vec4 frame;
uniform float azimuth;
uniform vec2 dims;
void main(){
    float a=azimuth;
    vec3 eye=vec3(sin(a)*7.3,-cos(a)*7.3,3.58);
    vec3 z=normalize(eye-vec3(0.,0.,.965)),x=vec3(cos(a),sin(a),0.),y=cross(z,x);
    vec3 p=P+N*((textureLod(heightMap,T,1.65).r-.5)*relief);
    vec3 dp=p-eye;
    float w=dot(dp,-z);
    vec2 local=vec2(dot(x,dp),-dot(y,dp))/w*2.667;
    vec2 xy=(frame.xy+local*frame.zw)/dims;
    gl_Position=vec4((xy*2.-1.)*w, w*1.2-9.,w);
    position=p;normal=N;texcoord=T;
}
