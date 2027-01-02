FROM node:22-slim
# OpenCode runs with no internet route, so everything it would fetch is installed here.
RUN apt-get update \
 && apt-get install -y --no-install-recommends ripgrep python3 \
 && npm install -g @opencode/cli@2.7.0
# No model catalogue fetch, and none of the hosted free models in the list.
ENV OPENCODE_DISABLE_MODELS_FETCH=1 \
    OPENCODE_DISABLE_FREE_MODELS=1
# uid 1000, so it can write to a workspace owned by the first user on the Spark.
USER node
RUN mkdir -p /home/node/.config/opencode
WORKDIR /workspace
COPY --chown=node opencode.json /home/node/.config/opencode/opencode.json
ENTRYPOINT ["opencode"]
