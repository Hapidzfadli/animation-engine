// Pencahayaan wajah lembut (resep "Terus, Terus... Hop!"): kunci membungkus, isi langit biru, pantulan hangat.
#define ACTOR_LIGHTING
vec3 accessory(vec2 p,vec3 skin,float who) {return skin;}

const vec3 W_TERANG[9]=vec3[9](vec3(.95,1.,.93),vec3(.86,.94,1.04),vec3(1.08,.95,.85),vec3(1.,.98,.95),vec3(1.16,.96,.8),vec3(.86,.88,1.02),vec3(1.16,1.,.84),vec3(1.,.93,1.),vec3(1.14,.95,.82));
const vec3 W_TEDUH[9]=vec3[9](vec3(.55,.72,.72),vec3(.5,.6,.85),vec3(.76,.6,.72),vec3(.74,.78,.96),vec3(.82,.56,.66),vec3(.46,.5,.84),vec3(.82,.64,.74),vec3(.6,.54,.82),vec3(.76,.56,.74));
vec3 portrait(vec3 base,vec3 n,vec3 view,vec3 local,float who) {
    // Wajah nyaris datar seperti gambar tangan: satu bayangan lembut di sisi jauh, warna ikut suasana.
    vec3 key=normalize(vec3(-.42,.62,.66));
    float nv=sat(dot(n,view));
    float facing=smoothstep(-.5,.25,dot(n,key));
    int w=suasana();
    vec3 c=base*mix(W_TEDUH[w],W_TERANG[w],facing);
    c*=1.-.12*smoothstep(.5,1.,-local.y);
    return mix(vec3(.068,.072,.133),c,smoothstep(.016,.086,nv+.024*local.y));
}
