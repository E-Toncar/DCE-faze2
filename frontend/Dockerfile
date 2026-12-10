FROM almalinux:9.5

RUN dnf install -y python3 python3-pip && dnf clean all
RUN pip3 install Flask==3.1.0 requests==2.32.3

COPY frontend.py /opt/frontend/
COPY templates /opt/frontend/templates
COPY static /opt/frontend/static

CMD ["python3", "/opt/frontend/frontend.py"]
