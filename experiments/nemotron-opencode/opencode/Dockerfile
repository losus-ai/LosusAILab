FROM node:22-slim
RUN npm install -g opencode-ai && useradd -m dev
USER dev
WORKDIR /workspace
COPY --chown=dev opencode.json /home/dev/.config/opencode/opencode.json
ENTRYPOINT ["opencode"]
