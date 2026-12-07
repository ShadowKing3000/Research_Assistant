FROM python:3.11-slim

# Install system dependencies for PyMuPDF, OpenCV, and Tesseract OCR
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    libglib2.0-0 \
    libgl1-mesa-glx \
    libsm6 \
    libxext6 \
    libxrender-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Ensure data directories exist before volume mounts
RUN mkdir -p /app/data/pdfs /app/data/extracted_text /app/data/vector_db /app/data/page_images /app/reports

EXPOSE 8501

# Run Streamlit in headless mode for Docker
CMD ["streamlit", "run", "streamlit_app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]