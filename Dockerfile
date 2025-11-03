
# **Dockerfile**

# the database initialization logic (via `schema.sql`):

# ```dockerfile
# ==========================
# Eisenhower TaskFlow Dockerfile
# ==========================

# Stage 1: Base Image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy project files
COPY . /app

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Expose Flask default port
EXPOSE 5000

# Set environment variables
ENV FLASK_APP=run.py
ENV FLASK_RUN_HOST=0.0.0.0

# Default command
CMD ["flask", "run"]
