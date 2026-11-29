# Fallback for a Render Docker service created with the repo root as build context (no Root Directory set).
# Builds the renderer slice. If Root Directory is `renderer`, renderer/Dockerfile is used instead and this file is ignored.
FROM node:22-slim
WORKDIR /app
COPY renderer/package.json renderer/package-lock.json ./
RUN npm ci
COPY renderer/ .
RUN mkdir -p /data/builds /app/.work && chown -R node:node /data /app/.work
ENV BUILDS_DIR=/data/builds PORT=8787
USER node
EXPOSE 8787
CMD ["sh", "-c", "node server.js & exec node worker.js"]
