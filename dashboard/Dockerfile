FROM python:3.10-slim

WORKDIR /app

# Copy requirements (relative to build context ./dashboard)
COPY requirements.txt /app/requirements.txt

# Install dependencies
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy the rest of dashboard code into container
COPY . /app/

EXPOSE 8501
CMD ["streamlit", "run", "streamlit_app.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
