ARG BASE_IMAGE
FROM ${BASE_IMAGE}

# The DTK PyTorch base includes the native build tools.
RUN git --version && cmake --version && ninja --version && g++ --version

# Keep the DTK build of PyTorch when installing InfiniOps development dependencies.
ARG PIP_INDEX_URL
RUN python3 -c 'from importlib.metadata import version; print("torch==" + version("torch"))' \
        > /etc/pip-constraints.txt
ENV PIP_CONSTRAINT=/etc/pip-constraints.txt
RUN python3 -m pip install --no-cache-dir \
        ${PIP_INDEX_URL:+--index-url "$PIP_INDEX_URL"} \
        'scikit-build-core>=1.1.1' pybind11 libclang packaging pyyaml jinja2 \
        pytest pytest-cov pytest-xdist ruff==0.15.22

# InfiniOps links against DTK's CUDA compatibility runtime.
ENV LD_LIBRARY_PATH=/opt/dtk/cuda/cuda/lib64:${LD_LIBRARY_PATH}
WORKDIR /workspace
