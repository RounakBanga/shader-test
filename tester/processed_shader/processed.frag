#version 330 core

uniform vec2 resolution;
uniform float sceneTime;
uniform float zoom;
uniform vec2 pan;
uniform float rotation;

in vec2 v_uv;
out vec4 fragColor;

#define TWO_PI 6.28318530718
#define smoothing 0.006
#define lineSize 0.01

#define MountainLayerThreecol vec3(26.0, 65.0, 74.0) / 255.0
#define MountainLayerFourCol vec3(14.0, 49.0, 55.0) / 255.0
#define SunflowerInsideOne vec3(203.0, 77.0, 23.0) / 255.0
#define SunflowerInsideTwo vec3(134.0, 71.0, 48.0) / 255.0
#define SunflowerInsideThree vec3(158.0, 159.0, 33.0) / 255.0
#define SunflowerLeavesOne vec3(247.0, 214.0, 0.0) / 255.0
#define SunflowerLeavesTwo vec3(236.0, 168.0, 3.0) / 255.0
#define SunflowerStem vec3(97.0, 128.0, 52.0) / 255.0
#define SunflowerStemBright vec3(176.0, 186.0, 53.0) / 255.0
#define FieldDark vec3(44.0, 62.0, 40.0) / 255.0
#define FieldMid vec3(94.0, 121.0, 62.0) / 255.0

float hash12(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

vec2 hash22(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.xx + p3.yz) * p3.zy);
}

vec2 rotate2D(vec2 st, float a) {
    float s = sin(a);
    float c = cos(a);
    return mat2(c, -s, s, c) * st;
}

float st(float a, float b, float s) {
    return smoothstep(a - s, a + s, b);
}

float noise(in vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(
        mix(dot(hash22(i + vec2(0.0, 0.0)), f - vec2(0.0, 0.0)),
            dot(hash22(i + vec2(1.0, 0.0)), f - vec2(1.0, 0.0)), u.x),
        mix(dot(hash22(i + vec2(0.0, 1.0)), f - vec2(0.0, 1.0)),
            dot(hash22(i + vec2(1.0, 1.0)), f - vec2(1.0, 1.0)), u.x), u.y);
}

float s_noise(vec2 p) {
    return noise(p) * 0.5 + 0.5;
}

float fbm(vec2 p) {
    float v = 0.0;
    float a = 0.5;
    vec2 shift = vec2(100.0);
    mat2 rot = mat2(cos(0.5), sin(0.5), -sin(0.5), cos(0.5));
    for (int i = 0; i < 5; ++i) {
        v += a * s_noise(p);
        p = rot * p * 2.0 + shift;
        a *= 0.5;
    }
    return v;
}

float randOneD(float x) {
    return fract(sin(x * 52.163) * 268.2156);
}

vec2 normalizeCoords(vec2 fragCoord) {
    return fragCoord / resolution;
}

vec2 centerCoords(vec2 uv) {
    uv = uv * 2.0 - 1.0;
    uv.x *= resolution.x / resolution.y;
    return uv;
}

vec2 zoomCoords(vec2 uv) {
    return uv / max(zoom, 0.0001);
}

vec2 rotateCoords(vec2 uv) {
    return rotate2D(uv, rotation);
}

vec2 panCoords(vec2 uv) {
    return uv - pan;
}

vec2 applyCamera(vec2 fragCoord) {
    vec2 uv = normalizeCoords(fragCoord);
    uv = centerCoords(uv);
    uv = zoomCoords(uv);
    uv = rotateCoords(uv);
    uv = panCoords(uv);
    return uv;
}

void drawHalfVectorWithLength(
    vec2 origin,
    vec2 vector,
    float len,
    vec2 uv,
    float size,
    vec3 lineColor,
    inout vec3 sceneColor
) {
    uv -= origin;
    float v2 = dot(vector, vector);
    float vUv = dot(vector, uv);
    vec2 p = vector * vUv / v2;
    float d = distance(p, uv);
    float m = 1.0 - step(0.0, vUv / v2);
    m += step(len, vUv / v2);
    sceneColor = mix(lineColor, sceneColor, clamp(smoothstep(size, size + 0.01, d) + m, 0.0, 1.0));
}

void drawStemLeave(
    vec2 origin,
    vec2 vector,
    float len,
    vec2 uv,
    float size,
    vec3 lineColor,
    inout vec3 sceneColor
) {
    uv -= origin;
    float v2 = dot(vector, vector);
    float vUv = dot(vector, uv);
    uv.y += pow(vUv / len, 2.0) * 4.0;
    vec2 p = vector * vUv / v2;
    float d = distance(p, uv);
    float m = 1.0 - step(0.0, vUv / v2);
    m += step(len, vUv / v2);
    size *= smoothstep(0.5, 0.0, abs(vUv - 0.5) / len) * 0.5;
    sceneColor = mix(lineColor, sceneColor, clamp(smoothstep(size, size + 0.01, d) + m, 0.0, 1.0));
}

void drawPetals(vec2 uv, inout vec3 col, float seed, float offset, vec3 petalColor) {
    float leavesSpread = 0.35;
    vec2 petalSpace = vec2(fract((offset + uv.x) * TWO_PI * leavesSpread), uv.y);
    float petalSpaceID = floor((uv.x + offset) * TWO_PI * leavesSpread);
    float petalLength = 1.0;
    float petalThickness = smoothstep(-0.01, 1.0, pow(1.0 - (petalSpace.y / petalLength), 0.85)) * 0.9
        - smoothstep(0.7, 0.0, petalSpace.y / petalLength);
    petalSpace.x += sin((petalSpace.y + randOneD(petalSpaceID + seed) * TWO_PI) * 4.0) * 0.3
        * smoothstep(0.5, 1.0, (petalSpace.y / petalLength));
    drawHalfVectorWithLength(vec2(0.5, 0.0), vec2(0.0, 1.0), 1.0, petalSpace, petalThickness, petalColor, col);
}

void drawSunFlower(vec2 uv, float seed, inout vec3 col, float mask) {
    vec2 strokeWarp = vec2(s_noise(uv * 20.0), s_noise(uv * 20.0 + 10.0)) * 0.08;
    vec2 wUv = uv + strokeWarp;
    float paintStroke = fbm(uv * 25.0) * 0.25;

    vec2 stemUv = wUv;
    float flowAmount = sin(stemUv.y * 1.5 - sceneTime * 2.0 + seed * TWO_PI) * 0.2;
    float bendFactor = smoothstep(-7.0, 0.0, stemUv.y);
    stemUv.x -= flowAmount * bendFactor;

    drawHalfVectorWithLength(vec2(0.0), vec2(0.0, -1.0), 7.0, stemUv, 0.15, SunflowerStem + paintStroke, col);
    drawStemLeave(vec2(0.0, -2.0 + randOneD(seed + 5.125) * -2.0),
                  normalize(vec2(max(0.2, randOneD(seed + 712.125)), (randOneD(seed + 81.215) - 0.3) * 0.3)),
                  5.0, stemUv, 0.3 + randOneD(seed + 12.125) * 0.4, SunflowerStemBright + paintStroke, col);
    drawStemLeave(vec2(0.0, -3.0 + randOneD(seed + 61.125) * -2.0),
                  normalize(vec2(-1.0 * max(0.2, randOneD(seed + 4.25)), (randOneD(seed + 73.25) - 0.3) * 0.3)),
                  5.0, stemUv, 0.3 + randOneD(seed + 0.125) * 0.4, SunflowerStem + paintStroke, col);

    vec2 headUv = wUv;
    float headFlow = sin(-sceneTime * 2.0 + seed * TWO_PI) * 0.2;
    headUv.x -= headFlow;
    headUv = vec2(atan(headUv.y, headUv.x), length(headUv) * 0.55);

    float spinSpeed = 0.15 + (randOneD(seed) * 0.1);
    headUv.x -= sceneTime * spinSpeed;

    vec3 drawnFlower = col;
    drawPetals(headUv, drawnFlower, 53.126 + seed, 0.4 + randOneD(seed), SunflowerLeavesTwo + paintStroke);
    drawPetals(headUv, drawnFlower, 0.0 + seed, randOneD(seed + 7.125) * -0.5, SunflowerLeavesOne + paintStroke);

    float centerMask = smoothstep(lineSize, lineSize + smoothing, 0.45 - headUv.y);
    if (centerMask > 0.0) {
        float yd = 20.0;
        float rId = floor((headUv.y + 0.01) * yd);
        float xd = max(4.0, floor(rId * TWO_PI * 0.8));
        float spiralAngle = headUv.x + headUv.y * 5.0 + seed * 10.0;
        float segX = (spiralAngle / TWO_PI) * xd;
        float segY = (headUv.y + 0.01) * yd;
        vec2 cellId = vec2(floor(segX), floor(segY));
        vec2 lc = vec2(fract(segX), fract(segY));
        float n = s_noise(cellId * 5.0 + seed);
        lc += (vec2(s_noise(cellId * 3.0), s_noise(cellId * 7.0)) - 0.5) * 0.4;
        float dashMask = st(abs(lc.x - 0.5), 0.4, 0.08) * st(abs(lc.y - 0.5), 0.4, 0.08);
        vec3 midRing = mix(SunflowerInsideTwo, SunflowerInsideThree, n);
        vec3 centerBgCol = mix(SunflowerInsideOne, midRing, smoothstep(0.45, 0.20, headUv.y));
        centerBgCol = mix(centerBgCol, SunflowerInsideThree, smoothstep(0.12, 0.0, headUv.y));
        vec3 strokeCol = centerBgCol * (1.1 + n * 0.4);
        vec3 gapCol = centerBgCol * 0.4;
        vec3 finalCenterCol = mix(gapCol, strokeCol, dashMask);
        drawnFlower = mix(drawnFlower, finalCenterCol, centerMask);
    }

    col = mix(col, drawnFlower, mask);
}

void drawSunFlowerField(
    vec2 ogUv,
    float seed,
    vec2 offset,
    float fieldMask,
    float totalMovementSpeed,
    inout vec3 col,
    float tiling
) {
    ogUv += offset;
    ogUv.x += sceneTime * totalMovementSpeed;
    vec2 flowerRepeatedSpace = vec2(fract(ogUv.x * tiling), ogUv.y * tiling);
    vec2 idFlowerCoord = vec2(floor(ogUv.x * tiling), seed * 21.215);
    flowerRepeatedSpace -= vec2(0.5) + vec2(0.15, 0.5) * (randOneD(dot(idFlowerCoord, vec2(1.126, 26.6))) - 0.5);
    flowerRepeatedSpace *= 4.0 + 0.2 * (randOneD(dot(idFlowerCoord, vec2(8.136, 5.316))) - 0.5);
    drawSunFlower(flowerRepeatedSpace, randOneD(dot(idFlowerCoord, vec2(21.126, 8.3216))), col, fieldMask);
}

vec3 mountainLayer(vec2 uv, vec2 sh) {
    vec3 f = vec3(0.0);
    if (uv.y < 0.25) {
        float cld = noise(-sh * vec2(0.5, 1.0) - vec2(sceneTime * 0.2, 0.0));
        cld = 1.0 - smoothstep(0.0, 0.15, cld) * 0.5;
        vec2 u = (uv - vec2(0.0, 0.25)) * vec2(1.0, 15.0);
        vec2 id = floor(u);
        float sm = 3.0 / resolution.y;
        for (float i = 1.0; i > -1.0; i--) {
            if (id.y + i < 0.0) {
                vec2 lc = fract(u) - 0.5;
                lc.y = (lc.y + (sin(uv.x * 8.0 - sceneTime * 0.8 + id.y + i)) * 0.3 - i) * 4.0;
                float h = hash12(vec2(id.y + i, floor(lc.y)));
                float xd = 6.0 + h * 4.0;
                float yd = 30.0;
                lc.x = uv.x * xd + sh.x * 9.0;
                lc.x += sin(sceneTime * (0.2 + h * 1.5)) * 0.5;
                h = 0.8 * smoothstep(5.0, 0.0, abs(floor(lc.x))) * cld + 0.1;
                vec3 mtnBase = MountainLayerFourCol;
                vec3 mtnHigh = MountainLayerThreecol;
                f = mix(f, mix(mtnBase, mtnHigh, h), st(lc.y, 0.0, sm * yd));
                lc += noise(lc * vec2(3.0, 0.5)) * vec2(0.1, 0.6);
                vec3 strokeCol = (0.6 + 0.76 * cos(6.3 * (hash12(floor(lc)) * 0.1 + 0.35) + vec4(0.0, 23.0, 21.0, 0.0))).rgb
                    * (1.2 + floor(lc.y) * 0.17);
                f = mix(
                    f,
                    mix(strokeCol, FieldMid, h),
                    st(lc.y, 0.0, sm * xd)
                        * st(abs(fract(lc.x) - 0.5), 0.48, sm * xd)
                        * st(abs(fract(lc.y) - 0.5), 0.3, sm * yd)
                );
            }
        }
    }
    return f;
}

vec3 fieldLayer(vec2 uv, vec2 uvSun, float movement) {
    float fieldMask = smoothstep(0.05, 0.15, 0.1 - uv.y);
    vec3 fieldBaseColor = mix(
        FieldMid + pow(s_noise((uvSun + vec2(movement * 4.7, 0.0)) * 20.0), 2.0) * 0.05,
        SunflowerLeavesOne + pow(s_noise((uvSun + vec2(movement, 0.0)) * 20.0), 2.0) * 0.05,
        smoothstep(-0.2, 0.0, uvSun.y)
    );
    fieldBaseColor = mix(
        fieldBaseColor,
        FieldDark + pow(s_noise((uvSun + vec2(movement * 6.2, 0.0)) * 20.0), 2.0) * 0.05,
        smoothstep(-0.6, -1.4, uvSun.y)
    );
    return fieldBaseColor * fieldMask;
}

vec4 cypressTree(vec2 uv, vec2 treePos) {
    vec4 treeColor = vec4(0.0);
    float T = sin(sceneTime * 0.5);
    float sm = 3.0 / resolution.y;
    if (abs(uv.x + treePos.x - 0.1 - T * 0.1) < 0.6) {
        vec2 u = uv + treePos;
        u.x -= sin(u.y + 1.0) * 0.2 * (T + 0.75);
        u += noise(u * 4.5 - 7.0) * 0.25;
        float xd = 10.0;
        float yd = 60.0;
        vec2 t = u * vec2(1.0, yd);
        float h = hash12(floor(t.yy));
        t.x += h * 0.01;
        t.x *= xd;
        vec2 lc = fract(t);
        float m = st(abs(t.x - 0.5), 0.5, sm * xd) * step(abs(t.y + 20.0), 45.0);
        vec3 c = mix(vec3(0.07), vec4(0.5, 0.3, 0.0, 1.0).rgb * (0.4 + h * 0.4), st(abs(lc.y - 0.5), 0.4, sm * yd) * st(abs(lc.x - 0.5), 0.45, sm * xd));
        xd = 30.0;
        yd = 15.0;
        for (float xs = 0.0; xs < 4.0; xs++) {
            u = uv + treePos + vec2(xs / xd * 0.5 - (T + 0.75) * 0.15, -0.7);
            u += noise(u * vec2(2.0, 1.0) + vec2(-sceneTime + xs * 0.05, 0.0)) * vec2(-0.25, 0.1) * smoothstep(0.5, -1.0, u.y + 0.7) * 0.75;
            t = u * vec2(xd, 1.0);
            h = hash12(floor(t.xx) + xs * 1.4);
            yd = 5.0 + h * 7.0;
            t.y *= yd;
            vec2 sh = t;
            lc = fract(t);
            h = hash12(t - lc);
            t = (t - lc) / vec2(xd, yd) + vec2(0.0, 0.7);
            m = (step(0.0, t.y) * step(length(t), 0.45) + step(t.y, 0.0) * step(-0.7 + sin((floor(u.x) + xs * 0.5) * 15.0) * 0.2, t.y))
                * step(abs(t.x), 0.5) * st(abs(lc.x - 0.5), 0.35, sm * xd * 0.5);
            lc += noise(sh * vec2(1.0, 3.0)) * vec2(0.3, 0.3);
            vec3 f = (0.6 + 0.76 * cos(6.3 * ((h + (sin(sceneTime * 0.2) * 0.5 + 0.5)) * 0.2) + vec4(0.0, 23.0, 21.0, 0.0))).rgb - t.x;
            c = mix(c, mix(f * 0.15, f * 0.6 * (0.7 + xs * 0.2), st(abs(lc.y - 0.5), 0.47, sm * yd) * st(abs(lc.x - 0.5), 0.2, sm * xd)), m);
        }
        treeColor = vec4(c, clamp(m, 0.0, 1.0));
    }
    return treeColor;
}

vec3 composeScene(vec2 uv, vec2 fragCoord) {
    vec3 color = vec3(0.0);
    vec2 ogUv = fragCoord / resolution.y;
    vec2 sunPos = vec2(resolution.x / resolution.y * 0.45, -0.45);
    vec2 treePos = vec2(-resolution.x / resolution.y * 0.2, -0.2);
    vec2 sh = rotate2D(sunPos, noise(uv + sceneTime * 0.25) * 0.3);

    if (uv.y > -0.8) {
        color = mountainLayer(uv, sh);
        vec2 sunUv = uv - sunPos;
        vec2 spunUv = rotate2D(sunUv, -sceneTime * 0.5);
        float dToSun = length(sunUv);
        float angle = atan(spunUv.y, spunUv.x);
        float rays = sin(angle * 12.0 + s_noise(spunUv * 15.0) * 2.0) * 0.03;
        float sunCore = smoothstep(0.12, 0.02, dToSun);
        float sunCorona = smoothstep(0.35, 0.1, dToSun + rays) * s_noise(spunUv * 20.0);
        vec3 sunColor = mix(vec3(0.9, 0.4, 0.0), vec3(1.0, 1.0, 0.2), smoothstep(0.15, 0.0, dToSun));
        float swirl = smoothstep(0.0, 0.8, sin(dToSun * 40.0 + angle * 4.0));
        sunColor += swirl * 0.3 * sunCore;
        color = mix(color, sunColor, clamp(sunCore + sunCorona, 0.0, 1.0));
    }

    color = mix(color, fieldLayer(uv, (fragCoord / resolution) - 0.5, sceneTime * 0.05), smoothstep(0.05, 0.15, 0.1 - uv.y));

    if (uv.y < 0.1) {
        vec3 tCol = color;
        float totalMovementSpeed = 0.05;
        drawSunFlowerField(ogUv, 0.0, vec2(0.51, -0.48), smoothstep(0.01, 0.05, 0.1 - ((fragCoord / resolution) - 0.5).y), totalMovementSpeed, tCol, 90.0);
        totalMovementSpeed *= 1.1;
        drawSunFlowerField(ogUv, 6.621, vec2(0.51, -0.46), smoothstep(0.01, 0.05, 0.1 - ((fragCoord / resolution) - 0.5).y), totalMovementSpeed, tCol, 50.0);
        totalMovementSpeed *= 1.1;
        drawSunFlowerField(ogUv, 7.23, vec2(0.51, -0.43), smoothstep(0.01, 0.05, 0.1 - ((fragCoord / resolution) - 0.5).y), totalMovementSpeed, tCol, 29.0);
        totalMovementSpeed *= 1.1;
        drawSunFlowerField(ogUv, 12.6, vec2(0.51, -0.4), smoothstep(0.01, 0.05, 0.1 - ((fragCoord / resolution) - 0.5).y), totalMovementSpeed, tCol, 22.0);
        totalMovementSpeed *= 1.1;
        drawSunFlowerField(ogUv, -7.21, vec2(0.51, -0.35), smoothstep(0.01, 0.05, 0.1 - ((fragCoord / resolution) - 0.5).y), totalMovementSpeed, tCol, 15.0);
        totalMovementSpeed *= 1.1;
        drawSunFlowerField(ogUv, 2.125, vec2(0.51, -0.3), smoothstep(0.01, 0.05, 0.1 - ((fragCoord / resolution) - 0.5).y), totalMovementSpeed, tCol, 12.0);
        color = tCol;
    }

    if (uv.y < 0.1) {
        vec3 tCol = color;
        float totalMovementSpeed = 0.05;
        totalMovementSpeed *= 1.2;
        drawSunFlowerField(ogUv, 1.0, vec2(1.126, -0.2), smoothstep(0.01, 0.05, 0.1 - ((fragCoord / resolution) - 0.5).y), totalMovementSpeed, tCol, 8.0);
        totalMovementSpeed *= 1.2;
        drawSunFlowerField(ogUv, 5.0, vec2(0.0, -0.05), smoothstep(0.01, 0.05, 0.1 - ((fragCoord / resolution) - 0.5).y), totalMovementSpeed, tCol, 4.0);
        totalMovementSpeed *= 1.3;
        drawSunFlowerField(ogUv, 71.612, vec2(0.0, 0.1), smoothstep(0.01, 0.05, 0.1 - ((fragCoord / resolution) - 0.5).y), totalMovementSpeed, tCol, 3.0);
        color = tCol;
    }

    vec4 tree = cypressTree(uv, treePos);
    color = mix(color, tree.rgb, tree.a);
    color -= fbm(uv * 100.0) * 0.05;
    return color;
}

void main() {
    vec2 fragCoord = gl_FragCoord.xy;
    vec2 uv = applyCamera(fragCoord);

    vec3 color = vec3(0.0);
    color = composeScene(uv, fragCoord);

    fragColor = vec4(color, 1.0);
}
