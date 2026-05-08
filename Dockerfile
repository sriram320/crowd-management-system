# Dockerfile
FROM python:3.10-slim

# Install system dependencies for OpenCV and other libs
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements and install
COPY tech_stack_requirements.md .
# Extracting requirements from the md file is hard, so we'll just install common ones manually
# or assume there's a requirements.txt (I should create one)
RUN pip install --no-cache-dir \
    fastapi \
    uvicorn[standard] \
    pydantic \
    ultralytics \
    opencv-python-headless \
    pyyaml \
    requests \
    httpx \
    numpy \
    matplotlib \
    scipy \
    langgraph \
    langchain \
    langchain-core \
    aiohttp \
    boto3 \
    python-dotenv \
    --extra-index-url https://download.pytorch.org/whl/cpu

# Copy the rest of the application
COPY . .

# Expose ports
EXPOSE 8000

# Start the pipeline and server
CMD ["python", "vision_pipeline.py"]
