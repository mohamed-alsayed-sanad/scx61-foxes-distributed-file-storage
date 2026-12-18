FROM python:3.12-slim

# OpenMPI + compiler (mpi4py is built against the system MPI)
RUN apt-get update && apt-get install -y --no-install-recommends \
        openmpi-bin libopenmpi-dev build-essential bash \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV HOST=0.0.0.0 \
    OMPI_ALLOW_RUN_AS_ROOT=1 \
    OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1 \
    OMPI_MCA_rmaps_base_oversubscribe=1
CMD ["python", "run.py"]
