# Kafka native client

What this is: the **direct** Kafka client library — the Kafka protocol implementation embedded in your process. What it is not: a gRPC service or generated stubs. For cross-language/browser clients over gRPC, use `kafka-grpc` plus `kafka-proxy`. Decision guide: [KAFKA.md](KAFKA.md) ("Which Kafka package do I need?").

An in-process Kafka protocol client for native applications:
the Kafka wire implementation runs in your process — no proxy
process, no gRPC hop. It speaks the Kafka binary protocol to
Apache Kafka (KRaft) or Redpanda, negotiating API versions
per connection.

Three form factors share one wire implementation:

- **kafka-native** (this repo) — in-process library: Rust
  crate, C ABI, per-language FFI wrappers. Native only.
- **kafka-grpc** — generated client stubs over gRPC
  transports from [grpc-over-datachannels](https://github.com/browser-grpc/grpc-over-datachannels);
  browser OK, reaches a broker through the proxy.
- **kafka-proxy** — the [sidecar](https://github.com/browser-grpc/kafka-proxy)
  that bridges the two.

This repository is a generated export (version v0.52.0).


## Support

If this project saves you time, Bitcoin tips help keep it maintained — gratefully accepted at [bc1qxmuahw98un4e5j84we4yptxncsy83c4pcx3dln](bitcoin:bc1qxmuahw98un4e5j84we4yptxncsy83c4pcx3dln).

## Use

Rust:

```toml
kafka-native = "0.1"
```

```rust
let broker = kafka_native::Broker::new(config);
broker.create_topics(vec![("events".into(), 3, 1)], 30_000, false).await?;
```

C: link `libkafka_native` and include
`crates/kafka-service/include/kafka_native.h`. Calls take a
method name and the protobuf-encoded request and return the
protobuf-encoded response.

Python (stdlib `ctypes`, same generated messages as the
gRPC client):

```python
from grpcdc.kafka_native import NativeKafkaClient
client = NativeKafkaClient("127.0.0.1:9092")
```

Surface: metadata, produce/consume, producer sessions
(idempotence, transactions), consumer groups, and the admin
operations (configs, partitions, delete-records, groups,
ACLs, transactions) — see [KAFKA.md](KAFKA.md). Plaintext
brokers only for now; SASL/TLS stay on the sidecar path.

## Tests

```sh
docker build -f docker/kafka-native-ci.Dockerfile -t kafka-native-ci .
docker run --rm kafka-native-ci
```

That runs, against real Apache Kafka **and** Redpanda fixtures:
`cargo test` for both crates (unit tests plus `Broker` and
`KafkaService` produce/consume integration tests), the C ABI
smoke test, and the Python produce/consume e2e. Per-language
FFI wrapper tests for the other generated languages run in
the main grpc-over-datachannels repo (`make test-kafka`).

GitHub Actions runs the same image on every push.
