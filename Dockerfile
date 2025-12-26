# Use official Python runtime as a parent image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
# gcc/g++ needed for building some python packages if wheels aren't valid
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first to leverage Docker cache
COPY backend/requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Expose ports
# 8000 = FastAPI (Backend), 8501 = Streamlit (Frontend)
EXPOSE 8000
EXPOSE 8501

# Define environment variables
# ENV OPENWEATHER_API_KEY=""
# ENV GOOGLE_MAPS_API_KEY=""

# Create a startup script to run both services
RUN echo "#!/bin/bash\n\
    # Initialize Database\n\
    python backend/database.py\n\
    \n\
    # Start FastAPI Backend in background\n\
    uvicorn backend.main:app --host 0.0.0.0 --port 8000 & \n\
    \n\
    # Start Streamlit on Cloud Run's dynamic port\n\
    streamlit run dashboard.py --server.port \${PORT:-8080} --server.address 0.0.0.0\n\
    wait" > start.sh && chmod +x start.sh

# Run the startup script
CMD ["./start.sh"]
