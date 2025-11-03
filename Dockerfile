FROM public.ecr.aws/docker/library/python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip3 install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

ENTRYPOINT ["uvicorn"]
CMD ["src.app.main:app", "--host", "0.0.0.0", "--port", "5000", "workers", '4']