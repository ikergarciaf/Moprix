FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY reconkit ./reconkit
RUN pip install --no-cache-dir . && useradd -m recon

USER recon
WORKDIR /home/recon
ENTRYPOINT ["reconkit"]
CMD ["--help"]
