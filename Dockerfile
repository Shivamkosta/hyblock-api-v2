# Use the official Python image from AWS ECR
FROM public.ecr.aws/docker/library/python:3.12-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file first to leverage Docker layer caching
COPY requirements.txt .

# Install dependencies
RUN pip3 install --no-cache-dir -r requirements.txt

# Install Cython
RUN pip3 install cython

# Copy the rest of the application code
COPY . .

# Compile the Cython code
RUN python3 setup.py build_ext --inplace

# Expose the port the app will run on
EXPOSE 8000

# Run the FastAPI server using uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]