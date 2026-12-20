#version 330
uniform vec4 frame;
out vec2 uv;
void main(){
    uv=vec2(gl_VertexID&1,gl_VertexID>>1);
    vec2 p=frame.xy+uv*frame.zw;
    gl_Position=vec4(p/vec2(960.,540.)-1.,0.,1.);
}
