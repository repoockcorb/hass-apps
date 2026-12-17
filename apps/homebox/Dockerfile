FROM ghcr.io/sysadminsmedia/homebox:v0.27.1
ENV HBOX_OPTIONS_ALLOW_ANALYTICS=false \
    HBOX_LOG_LEVEL=info \
    HBOX_LOG_FORMAT=text \
    HBOX_WEB_MAX_UPLOAD_SIZE=20
# Preserve upstream ENTRYPOINT and CMD; inject a persistent secret via a wrapper
COPY pepper.sh /usr/local/bin/homebox-pepper
RUN chmod 755 /usr/local/bin/homebox-pepper
ENTRYPOINT ["/usr/local/bin/homebox-pepper", "/app/api"]
CMD ["/data/config.yml"]
