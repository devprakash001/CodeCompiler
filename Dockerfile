FROM python:3.9-slim

RUN apt-get update && apt-get install -y \
    default-jre \
    default-jdk \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /code
COPY ./exec_scripts /code/exec_scripts
RUN chmod +x /code/exec_scripts/*.sh

CMD ["tail", "-f", "/dev/null"] 