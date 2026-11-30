# Kafka native CI — generated. DO NOT EDIT.
# Runs the full test stack against real Apache Kafka AND
# Redpanda fixtures, all inside the image: cargo test
# (unit + Broker/service integration) for both crates,
# the C ABI smoke, and the Python produce/consume e2e.
#   docker build -f docker/kafka-native-ci.Dockerfile -t kafka-native-ci .
#   docker run --rm kafka-native-ci
FROM rust:1-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends default-jdk-headless curl ca-certificates procps python3 gcc && rm -rf /var/lib/apt/lists/*
RUN curl -fsSL https://downloads.apache.org/kafka/4.3.1/kafka_2.13-4.3.1.tgz -o /tmp/kafka.tgz && mkdir -p /opt/kafka && tar -xzf /tmp/kafka.tgz -C /opt/kafka --strip-components=1 && rm /tmp/kafka.tgz
RUN curl -fsSL https://linux.pkg.redpanda.com/setup-redpanda.deb.sh | bash && apt-get update && apt-get install -y --no-install-recommends redpanda && rm -rf /var/lib/apt/lists/*
ENV KAFKA_HOME=/opt/kafka
WORKDIR /src
COPY crates ./crates
COPY python ./python
COPY proto ./proto
COPY scripts ./scripts
CMD ["bash", "scripts/run-e2e.sh"]
