FROM python:3.10-slim
WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir -r requirements.txt
CMD ["python", "detect_persons.py", "--input", "images", "--output", "detections.json"]
