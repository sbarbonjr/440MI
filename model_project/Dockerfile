FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn==23.0.0
COPY src ./src
ENV PYTHONPATH=/app/src PYTHONUNBUFFERED=1
# The build fails if the model does not pass the quality gate.
RUN python -m batchguard.train
EXPOSE 8002
CMD ["gunicorn", "--bind", "0.0.0.0:8002", "batchguard.serve:create_app()"]
