FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY reconza ./reconza
RUN pip install --no-cache-dir . && useradd -m reconza

USER reconza
WORKDIR /home/reconza
ENTRYPOINT ["reconza"]
CMD ["--help"]
