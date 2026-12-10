FROM almalinux:9.5

RUN dnf install -y python3 python3-pip && dnf clean all
RUN pip3 install Flask==3.1.0 Flask-SQLAlchemy==3.1.1 psycopg2-binary==2.9.10

COPY backend.py models.py /opt/backend/

CMD ["python3", "/opt/backend/backend.py"]
