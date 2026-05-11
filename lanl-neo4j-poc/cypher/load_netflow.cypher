LOAD CSV WITH HEADERS FROM 'file:///netflow_sample.csv' AS row
MERGE (src:Computer {id: row.src_host})
MERGE (dst:Computer {id: row.dst_host})
CREATE (src)-[:CONNECTED_TO {
  time: toInteger(row.time),
  duration: toInteger(row.duration),
  protocol: row.protocol,
  src_port: row.src_port,
  dst_port: row.dst_port,
  src_packets: toInteger(row.src_packets),
  dst_packets: toInteger(row.dst_packets),
  src_bytes: toInteger(row.src_bytes),
  dst_bytes: toInteger(row.dst_bytes)
}]->(dst);
