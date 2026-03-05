# Use a modern, officially supported Python image for VS Code
FROM mcr.microsoft.com/devcontainers/python:1-3.11-bookworm

# Remove the Yarn repository just in case, then update and install the PostgreSQL client
RUN rm -f /etc/apt/sources.list.d/yarn.list && \
    apt-get update && export DEBIAN_FRONTEND=noninteractive && \
    apt-get -y install --no-install-recommends postgresql-client && \
    apt-get clean && rm -rf /var/lib/apt/lists/*