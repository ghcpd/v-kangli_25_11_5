FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . /app
CMD ["python", "scripts/detect.py", "--images_dir", "images", "--output", "outputs/detections.json"]
