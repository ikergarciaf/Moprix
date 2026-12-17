FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY moprix ./moprix
RUN pip install --no-cache-dir . && useradd -m moprix

USER moprix
WORKDIR /home/moprix
ENTRYPOINT ["moprix"]
CMD ["--help"]
