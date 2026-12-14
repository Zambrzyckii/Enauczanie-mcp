FROM node:22-slim

RUN useradd --create-home --shell /bin/sh sandbox

RUN npm install --global @anthropic-ai/claude-code@2.1.346

WORKDIR /app
COPY operator_prompt.txt /app/operator_prompt.txt
COPY notes/ /app/notes/
COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

ENV HOME=/home/sandbox
USER sandbox
ENTRYPOINT ["/app/entrypoint.sh"]
