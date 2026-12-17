FROM ghcr.io/tracefinity/tracefinity:0.11.2
USER root
RUN rm -rf /app/storage && ln -s /data/tracefinity /app/storage
COPY run.py /usr/local/bin/ha-tracefinity.py
ENTRYPOINT ["python", "/usr/local/bin/ha-tracefinity.py"]
CMD ["supervisord", "-c", "/etc/supervisor/conf.d/tracefinity.conf"]
