#version 300 es
precision highp float;
precision highp int;
uniform sampler2D u_image0; // livre original RGBA 64x64
uniform sampler2D u_image1; // sprite RD Flow RGBA 64x64
uniform sampler2D u_image2; // couverture à plat 64x64
uniform sampler2D u_image3; // masque autorisé : blanc = modifiable
in vec2 v_texCoord;
layout(location=0) out vec4 fragColor0; // livre 64x64
layout(location=1) out vec4 fragColor1; // couverture à plat 64x64

// Placement (x, y, taille) sur la couverture à plat : Miasme I subtil.
const vec3 PETIT_1 = vec3(20.0, 6.0, 20.0);
const vec3 PETIT_2 = vec3(21.0, 44.0, 12.0);

vec4 fetchTop(sampler2D tex, ivec2 p) {
    ivec2 size = textureSize(tex, 0);
    if (p.x < 0 || p.y < 0 || p.x >= size.x || p.y >= size.y) return vec4(0.0);
    return texelFetch(tex, ivec2(p.x, size.y - 1 - p.y), 0);
}
vec4 spriteAt(vec2 flatPos, vec3 box) {
    vec2 t = (flatPos - box.xy) / box.z;
    if (t.x < 0.0 || t.y < 0.0 || t.x >= 1.0 || t.y >= 1.0) return vec4(0.0);
    vec4 s = fetchTop(u_image1, ivec2(floor(t * 64.0)));
    s.a = step(0.5, s.a); // pas de pixels semi-transparents
    return s;
}
vec4 placed(vec2 flatPos) {
    vec4 a = spriteAt(flatPos, PETIT_1);
    vec4 b = spriteAt(flatPos, PETIT_2);
    return b.a > 0.5 ? b : a;
}
vec2 projectToFlat(vec2 xy) {
    // Coins approximatifs : (36,4), (68,24), (28,44), (-4,24).
    vec2 p = xy - vec2(36.0, 4.0);
    float u = (20.0 * p.x + 40.0 * p.y) / 1440.0;
    float v = (-20.0 * p.x + 32.0 * p.y) / 1440.0;
    return vec2(u,v) * 64.0;
}
void main() {
    ivec2 xy = ivec2(int(floor(gl_FragCoord.x)), 63 - int(floor(gl_FragCoord.y)));
    vec4 base = fetchTop(u_image0, xy);
    vec4 flatBase = fetchTop(u_image2, xy);
    vec4 flatSprite = placed(vec2(xy) + vec2(0.5));
    fragColor1 = vec4(mix(flatBase.rgb, flatSprite.rgb, flatSprite.a), flatBase.a);

    // Ne modifie que les pixels de couverture autorisés. La texture originale,
    // pages, silhouette, bande et boucle sont conservées partout ailleurs.
    vec4 motif = placed(projectToFlat(vec2(xy) + vec2(0.5)));
    bool allowed = fetchTop(u_image3, xy).r > 0.5 && base.a > 0.5;
    if (allowed) {
        // Petite ombre portée décalée : seulement hors du sprite, appliquée
        // après le placement. Les pixels protégés restent intacts.
        vec4 shadowSource = placed(projectToFlat(vec2(xy) + vec2(-0.5, -0.5)));
        base.rgb = mix(base.rgb, motif.rgb, motif.a);
        if (shadowSource.a > 0.5 && motif.a < 0.5) base.rgb *= 0.82;
    }
    fragColor0 = base;
}
