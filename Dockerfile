FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# After the container is configured, 
# Within the container run the setup script and then start the API
CMD python3 setup.py && uvicorn api:app --host 0.0.0.0 --port 8000