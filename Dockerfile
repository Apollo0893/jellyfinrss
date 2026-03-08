# Use Python 3.11 slim base image for minimal footprint
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY src/ ./src/

# Expose port 5086 for HTTP traffic
EXPOSE 5086

# Set environment variables with defaults
ENV JELLYFIN_URL=http://192.168.0.67:8096
ENV PORT=5086

# Run the application
CMD ["python", "-m", "src.main"]
