FROM postgres:15

RUN apt-get update && apt-get install -y \
    python3-pip \
    python3-dev \
    gcc \
    libpq-dev \
    && pip3 install --break-system-packages patroni[etcd3] psycopg2-binary \
    && apt-get clean && rm -rf /var/lib/apt/lists/*
