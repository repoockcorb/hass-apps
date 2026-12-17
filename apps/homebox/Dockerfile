FROM ghcr.io/sysadminsmedia/homebox:0.27.1

ENV HBOX_OPTIONS_ALLOW_ANALYTICS=false \
    HBOX_LOG_FORMAT=text

RUN apk add --no-cache jq

COPY pepper.sh /usr/local/bin/homebox-pepper

RUN chmod 755 /usr/local/bin/homebox-pepper

ENTRYPOINT ["/usr/local/bin/homebox-pepper", "/app/api"]

CMD ["/data/config.yml"]
