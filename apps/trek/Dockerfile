FROM docker.io/mauriceboe/trek:5.1.3

RUN rm -rf /app/data /app/uploads \
    && ln -s /data/trek /app/data \
    && ln -s /data/uploads /app/uploads \
    && chown -h node:node /app/data /app/uploads

COPY options-env.js /usr/local/lib/trek-addon/options-env.js
COPY run.sh /usr/local/bin/trek-addon-run

RUN sed -i 's/\r$//' \
    /usr/local/bin/trek-addon-run \
    /usr/local/lib/trek-addon/options-env.js \
    && chmod 0755 /usr/local/bin/trek-addon-run

LABEL io.hass.name="TREK" \
      io.hass.description="Self-hosted collaborative travel planner" \
      io.hass.type="addon"

CMD ["/usr/local/bin/trek-addon-run"]
