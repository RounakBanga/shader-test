FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV MESA_GL_VERSION_OVERRIDE=3.3
ENV MESA_GLSL_VERSION_OVERRIDE=330

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libegl1-mesa-dev \
    libgl1-mesa-dev \
    libglu1-mesa-dev \
    libosmesa6-dev \
    mesa-utils \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace

COPY shader-task/ /workspace/shader-task/

RUN pip install --no-cache-dir \
    numpy \
    pillow \
    opencv-python-headless \
    scikit-image \
    moderngl \
    glcontext \
    PyOpenGL

WORKDIR /workspace/shader-task/evaluation

CMD ["python", "evaluate.py", "--shader", "../shader.frag", "--output-json", "test_results.json"]
