FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update &&\
    apt-get install -y libgl1-mesa-dev && \
    apt-get install -y python3.11-dev && \
    apt-get install -y python3-pip && \
    apt-get install -y wget && apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt /app/requirements.txt

RUN python3.11 -m pip install --upgrade pip
RUN python3.11 -m pip install -r requirements.txt
RUN python3.11 -m amplpy.modules install highs cbc gurobi

ARG MINIZINC_VERSION=2.9.0

RUN wget https://github.com/MiniZinc/MiniZincIDE/releases/download/$MINIZINC_VERSION/MiniZincIDE-$MINIZINC_VERSION-bundle-linux-x86_64.tgz
RUN tar -xvf MiniZincIDE-$MINIZINC_VERSION-bundle-linux-x86_64.tgz
ENV PATH="${PATH}:/app/MiniZincIDE-$MINIZINC_VERSION-bundle-linux-x86_64/bin"

ADD . /app

CMD ["/bin/bash"]
