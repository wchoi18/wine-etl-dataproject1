FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY pipeline.py .
COPY data/ data/
COPY expected/ expected/
COPY tests/ tests/
CMD ["python", "pipeline.py"]
