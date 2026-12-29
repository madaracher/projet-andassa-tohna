FROM mcr.microsoft.com/playwright/python:v1.63.0-noble

WORKDIR /project
COPY backend/requirements.txt backend/requirements.txt
COPY tests/e2e/requirements.txt tests/e2e/requirements.txt
RUN pip install --no-cache-dir -r tests/e2e/requirements.txt

COPY backend backend
COPY frontend frontend
COPY tests tests

CMD ["pytest", "-v", "-p", "no:cacheprovider", "tests/e2e"]
