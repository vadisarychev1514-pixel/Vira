# Vira playground server — бесплатный деплой (Render free web service, Docker).
# Образ: релизный компилятор v0.3.0 + libLLVM 19 (apt.llvm.org) + сервер,
# собранный тем же компилятором из tools/playground_server.lang.
# Сервер слушает PORT (Render подставляет), отдаёт /health и POST /api/run;
# статика сайта обслуживается GitHub Pages, сюда ходит только API.
FROM ubuntu:24.04

RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends \
        curl ca-certificates gnupg \
    && curl -fsSL https://apt.llvm.org/llvm-snapshot.gpg.key | gpg --dearmor -o /usr/share/keyrings/llvm.gpg \
    && echo "deb [signed-by=/usr/share/keyrings/llvm.gpg] https://apt.llvm.org/noble/ llvm-toolchain-noble-19 main" \
        > /etc/apt/sources.list.d/llvm.list \
    && apt-get update -qq \
    && apt-get install -y -qq --no-install-recommends libllvm19 \
    && rm -rf /var/lib/apt/lists/*

# Релизный комплект компилятора (lang + runtime/ + std/)
RUN mkdir -p /opt/vira \
    && curl -fsSL https://github.com/vadisarychev1514-pixel/Vira/releases/download/v0.3.0/vira-lang-0.3.0-linux-x86_64.tar.gz \
       | tar -xz -C /opt/vira

WORKDIR /app
COPY tools/playground_server.lang tools/playground_server.lang
RUN LD_LIBRARY_PATH=/usr/lib/llvm-19/lib /opt/vira/lang build tools/playground_server.lang -o /usr/local/bin/playground_server

ENV LD_LIBRARY_PATH=/usr/lib/llvm-19/lib
EXPOSE 8765
CMD ["sh", "-c", "exec /usr/local/bin/playground_server --port ${PORT:-8765} --lang /opt/vira/lang --site /app/_site"]
