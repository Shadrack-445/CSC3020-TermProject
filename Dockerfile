FROM python:3.12-slim

RUN useradd --create-home app && mkdir /data && chown app /data
USER app
WORKDIR /home/app

COPY barbershop.py .

ENV BARBER_DATA=/data/barbershop_data.json
ENV PYTHONUNBUFFERED=1
VOLUME /data

CMD ["python", "barbershop.py"]
