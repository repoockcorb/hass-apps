FROM ghcr.io/mealie-recipes/mealie:v3.33.0
USER root
ENV DB_ENGINE=sqlite DATA_DIR=/data/mealie ALLOW_SIGNUP=false
COPY run.sh /usr/local/bin/mealie-addon-run
RUN chmod 0755 /usr/local/bin/mealie-addon-run
ENTRYPOINT ["/usr/local/bin/mealie-addon-run"]
