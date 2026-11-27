# Optional container for GeoTechBench. Keeps code written by models (--agent python) inside it.
FROM python:3.12-slim
WORKDIR /src
COPY pyproject.toml README.md ./
COPY geotechbench ./geotechbench
RUN pip install --no-cache-dir ".[all]" && useradd -m runner && mkdir -p /work && chown runner /work
USER runner
WORKDIR /work
ENTRYPOINT ["gtb"]
CMD ["--help"]
