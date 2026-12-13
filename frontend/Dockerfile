FROM node:20-alpine

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm install

COPY . .

# Empty = same-origin via nginx (API proxied on :3000).
ARG REACT_APP_BASE_URL=
ARG REACT_APP_LIFE_TIME=86400
ENV REACT_APP_BASE_URL=$REACT_APP_BASE_URL
ENV REACT_APP_LIFE_TIME=$REACT_APP_LIFE_TIME

RUN npm run build

# Publish build into the shared volume, then stay up so compose healthcheck passes.
CMD ["sh", "-c", "mkdir -p /out && find /out -mindepth 1 -delete; cp -a /app/build/. /out/ && echo frontend_ready && exec tail -f /dev/null"]
