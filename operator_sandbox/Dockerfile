FROM node:22-slim
RUN npm install --global @anthropic-ai/claude-code@2.1.346
WORKDIR /app
COPY operator_prompt.txt /app/operator_prompt.txt
COPY notes/ /app/notes/
COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh
ENTRYPOINT ["/app/entrypoint.sh"]
