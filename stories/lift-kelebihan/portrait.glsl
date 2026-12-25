// Pencahayaan wajah lembut (resep "Terus, Terus... Hop!"): kunci membungkus, isi langit biru, pantulan hangat.
#define ACTOR_LIGHTING
vec3 accessory(vec2 p,vec3 skin,float who) {return skin;}

vec3 portrait(vec3 base,vec3 n,vec3 view,vec3 local,float who) {
    // Wajah nyaris datar seperti gambar tangan: satu bayangan lembut di sisi jauh, warna ikut suasana.
    vec3 key=normalize(vec3(-.42,.62,.66));
    float nv=sat(dot(n,view));
    float facing=smoothstep(-.5,.25,dot(n,key));
    vec3 terang=pilih(vec3(.97,.95,.92),vec3(1.16,.93,.78),vec3(.8,.84,1.02),vec3(.82,.9,1.));
    vec3 teduh=pilih(vec3(.72,.77,.95),vec3(.8,.58,.72),vec3(.42,.48,.8),vec3(.6,.72,1.));
    vec3 c=base*mix(teduh,terang,facing);
    c*=1.-.12*smoothstep(.5,1.,-local.y);
    c+=base*waktu().z*vec3(.42,.2,.02)*smoothstep(.1,.9,n.y*.5+.5);
    c=mix(c,c*vec3(1.14,.74,.7),.75*alarm());
    return mix(vec3(.068,.072,.133),c,smoothstep(.016,.086,nv+.024*local.y));
}
