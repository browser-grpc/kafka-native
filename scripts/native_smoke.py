"""Python native-client e2e against a real broker.

Drives libkafka_native through grpcdc.kafka_native with
the generated kafka_pb messages: create a unique topic,
produce three records, consume them back asserting
values and offsets, check ListOffsets / DescribeConfigs /
ListGroups, delete the topic. Broker address from argv.
"""

import sys
import time

sys.path.insert(0, '.')
from grpcdc.kafka_native import NativeKafkaClient
from grpcdc import kafka_pb

broker = sys.argv[1] if len(sys.argv) > 1 else '127.0.0.1:19092'
topic = 'native-e2e-%d' % time.time_ns()
c = NativeKafkaClient(broker)
try:
    md = c.Metadata(kafka_pb.MetadataRequest())
    assert len(md.brokers) >= 1, md
    r = c.CreateTopics(kafka_pb.CreateTopicsRequest(
        topics=[kafka_pb.NewTopic(
            name=topic, num_partitions=1, replication_factor=1)],
        timeout_ms=30_000))
    assert all(t.error_code == 0 for t in r.results), r
    deadline = time.time() + 30
    while time.time() < deadline:
        meta = c.Metadata(kafka_pb.MetadataRequest(topics=[topic]))
        found = [t for t in meta.topics if t.name == topic]
        if found and found[0].partitions:
            break
        time.sleep(0.2)
    else:
        raise AssertionError('topic never became visible')

    produced = c.Produce(kafka_pb.ProduceRequest(
        topic=topic, partition=0,
        records=[kafka_pb.Record(key=b'key-' + v, value=v)
                 for v in (b'one', b'two', b'three')],
        acks=kafka_pb.Acks.ACKS_ALL))
    assert produced.error_code == 0, produced
    assert produced.base_offset == 0, produced

    values = []
    offsets = []
    stream = c.Consume(kafka_pb.ConsumeRequest(
        topic=topic, partition=0, offset=-2,
        max_records=10, max_wait_ms=2_000))
    try:
        for chunk in stream:
            assert chunk.error_code == 0, chunk
            for rec in chunk.records:
                values.append(rec.value)
                offsets.append(rec.offset)
            if len(values) >= 3:
                break
    finally:
        stream.close()
    assert values == [b'one', b'two', b'three'], values
    assert offsets == [0, 1, 2], offsets

    off = c.ListOffsets(kafka_pb.ListOffsetsRequest(
        topic=topic, partition=0, timestamp=-1))
    assert off.error_code == 0 and off.offset == 3, off

    cfg = c.DescribeConfigs(kafka_pb.DescribeConfigsRequest(
        resource_type=kafka_pb.ConfigResourceType.CONFIG_RESOURCE_TOPIC,
        resource_name=topic,
        config_keys=['max.message.bytes']))
    assert cfg.error_code == 0, cfg
    assert any(v.name == 'max.message.bytes' for v in cfg.values), cfg

    g = c.ListGroups(kafka_pb.ListGroupsRequest())
    assert g.error_code == 0, g

    d = c.DeleteTopics(kafka_pb.DeleteTopicsRequest(
        topics=[topic], timeout_ms=30_000))
    assert all(t.error_code == 0 for t in d.results), d
    print('native_e2e: OK (produce/consume/offsets/configs/groups)')
finally:
    c.close()
