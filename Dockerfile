FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .
ENV AOB_DATABASE_URL=sqlite:////data/assetopsbench.db
RUN mkdir -p /data
EXPOSE 8000
CMD ["uvicorn", "assetopsbench.api:app", "--host", "0.0.0.0", "--port", "8000"]
