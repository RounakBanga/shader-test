from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import moderngl
import numpy as np
from PIL import Image


VERTEX_SHADER = """#version 330 core
out vec2 v_uv;
void main() {
    const vec2 pos[3] = vec2[3](
        vec2(-1.0, -1.0),
        vec2( 3.0, -1.0),
        vec2(-1.0,  3.0)
    );
    const vec2 uv[3] = vec2[3](
        vec2(0.0, 0.0),
        vec2(2.0, 0.0),
        vec2(0.0, 2.0)
    );
    gl_Position = vec4(pos[gl_VertexID], 0.0, 1.0);
    v_uv = uv[gl_VertexID];
}
"""


@dataclass(frozen=True)
class Camera:
    sceneTime: float
    zoom: float
    pan: tuple[float, float]
    rotation: float


def create_context() -> moderngl.Context:
    for backend in ("egl", "osmesa", None):
        try:
            if backend is None:
                return moderngl.create_standalone_context(require=330)
            return moderngl.create_standalone_context(require=330, backend=backend)
        except Exception:
            continue
    raise RuntimeError("Unable to create a headless OpenGL context")


def render_shader(shader_path: Path, width: int, height: int, camera: Camera) -> np.ndarray:
    ctx = create_context()
    frag_source = shader_path.read_text(encoding="utf-8")
    prog = ctx.program(vertex_shader=VERTEX_SHADER, fragment_shader=frag_source)
    texture = ctx.texture((width, height), 4)
    framebuffer = ctx.framebuffer(color_attachments=[texture])
    vao = ctx.vertex_array(prog, [])
    framebuffer.use()
    ctx.viewport = (0, 0, width, height)
    prog["resolution"].value = (float(width), float(height))
    prog["sceneTime"].value = float(camera.sceneTime)
    prog["zoom"].value = float(camera.zoom)
    prog["pan"].value = camera.pan
    prog["rotation"].value = float(camera.rotation)
    vao.render(mode=moderngl.TRIANGLES, vertices=3)
    data = framebuffer.read(components=4, alignment=1)
    image = np.frombuffer(data, dtype=np.uint8).reshape((height, width, 4))
    return np.flipud(image).copy()


def save_png(image: np.ndarray, output: Path) -> None:
    Image.fromarray(image, mode="RGBA").save(output)
