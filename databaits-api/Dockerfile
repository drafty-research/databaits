# FROM ubuntu:16.04
FROM python:3.8-slim-buster

# MAINTANER Your Name "shaun_wallace@brown.edu"

WORKDIR /python-docker

COPY requirements.txt requirements.txt
RUN pip3 install -r requirements.txt

COPY . .

CMD [ "python3", "-m" , "flask", "run", "--host=0.0.0.0"]