# Renderer slice: preview server + render worker in one container. Non-root.
FROM node:22-slim
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN mkdir -p /data/builds /app/.work && chown -R node:node /data /app/.work
ENV BUILDS_DIR=/data/builds PORT=8787
USER node
EXPOSE 8787
# Slice only: server and worker share the builds dir. Split into two services when deploying.
CMD ["sh", "-c", "node server.js & exec node worker.js"]
