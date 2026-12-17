ARG BUILD_FROM=mauriceboe/trek:5.1.3
# hadolint ignore=DL3006
FROM ${BUILD_FROM}

# Home Assistant mounts the add-on's persistent storage at /data. TREK always
# reads and writes /app/data and /app/uploads (the server reaches them through
# /app/server/data and /app/server/uploads), so those two become links into
# /data. Nothing is written to /data at build time; run.sh creates the dirs.
# The links are node-owned so the upstream entrypoint's ownership check is
# satisfied once run.sh has handed the real directories to node.
RUN rm -rf /app/data /app/uploads \
    && ln -s /data/trek /app/data \
    && ln -s /data/uploads /app/uploads \
    && chown -h node:node /app/data /app/uploads

COPY options-env.js /usr/local/lib/trek-addon/options-env.js
COPY run.sh /usr/local/bin/trek-addon-run
# Strip CR in case the files were checked out or copied on Windows.
RUN sed -i 's/\r$//' /usr/local/bin/trek-addon-run /usr/local/lib/trek-addon/options-env.js \
    && chmod 0755 /usr/local/bin/trek-addon-run

ARG BUILD_ARCH
ARG BUILD_VERSION
LABEL io.hass.name="TREK" \
      io.hass.description="Self-hosted, real-time collaborative travel planner" \
      io.hass.type="addon" \
      io.hass.arch="${BUILD_ARCH}" \
      io.hass.version="${BUILD_VERSION}"

# ENTRYPOINT (dumb-init) and HEALTHCHECK are inherited from the TREK image.
CMD ["/usr/local/bin/trek-addon-run"]
