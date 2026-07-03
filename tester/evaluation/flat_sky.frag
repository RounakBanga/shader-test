#version 330 core

uniform vec2 resolution;
uniform float sceneTime;
uniform float zoom;
uniform vec2 pan;
uniform float rotation;

out vec4 fragColor;

void main() {
    // Just a flat sky blue color, using uniforms to prevent unused uniform warnings
    vec3 sky_color = vec3(0.5, 0.7, 0.9) + 0.0001 * vec3(resolution.x * 0.0, sceneTime * 0.0, zoom * 0.0 + pan.x * 0.0 + rotation * 0.0);
    fragColor = vec4(sky_color, 1.0);
}
