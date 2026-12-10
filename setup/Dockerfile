FROM almalinux:9.5

RUN dnf install -y postgresql && dnf clean all

COPY create_schema.sql populate_schema.sql /opt/setup/

CMD psql -f /opt/setup/create_schema.sql && psql -f /opt/setup/populate_schema.sql
