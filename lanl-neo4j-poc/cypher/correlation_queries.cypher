// A. Count loaded graph
MATCH (c:Computer) RETURN count(c) AS computers;
MATCH (u:User) RETURN count(u) AS users;
MATCH (p:Process) RETURN count(p) AS processes;
MATCH ()-[r:CONNECTED_TO]->() RETURN count(r) AS flows;
MATCH ()-[r:STARTED_PROCESS]->() RETURN count(r) AS process_events;
MATCH ()-[r:AUTH_EVENT]->() RETURN count(r) AS auth_events;

// B. View network graph
MATCH p=(src:Computer)-[:CONNECTED_TO]->(dst:Computer)
RETURN p
LIMIT 50;

// C. View process graph
MATCH p=(host:Computer)-[:STARTED_PROCESS]->(proc:Process)
RETURN p
LIMIT 50;

// D. View auth graph
MATCH p=(user:User)-[:AUTH_EVENT]->(host:Computer)
RETURN p
LIMIT 50;

// E. Process followed by network connection within 15 minutes
MATCH (host:Computer)-[p:STARTED_PROCESS]->(proc:Process)
MATCH (host)-[f:CONNECTED_TO]->(dst:Computer)
WHERE f.time >= p.time
  AND f.time <= p.time + 900
RETURN
  host.id AS host,
  proc.name AS process,
  p.parent_process_name AS parent_process,
  dst.id AS connected_to,
  p.time AS process_time,
  f.time AS flow_time,
  f.dst_port AS dst_port,
  f.protocol AS protocol,
  f.dst_bytes AS dst_bytes
ORDER BY process_time
LIMIT 100;

// F. Authentication event followed by network connection within 15 minutes
MATCH (user:User)-[a:AUTH_EVENT]->(host:Computer)
MATCH (host)-[f:CONNECTED_TO]->(dst:Computer)
WHERE f.time >= a.time
  AND f.time <= a.time + 900
RETURN
  user.id AS user,
  host.id AS host,
  dst.id AS connected_to,
  a.event_id AS auth_event_id,
  a.logon_type AS logon_type,
  a.auth_package AS auth_package,
  a.time AS auth_time,
  f.time AS flow_time,
  f.dst_port AS dst_port,
  f.protocol AS protocol
ORDER BY auth_time
LIMIT 100;

// G. SMB / port 445 movement
MATCH (src:Computer)-[f:CONNECTED_TO]->(dst:Computer)
WHERE f.dst_port = "445"
RETURN
  src.id AS source,
  dst.id AS destination,
  f.time AS time,
  f.protocol AS protocol,
  f.src_bytes AS src_bytes,
  f.dst_bytes AS dst_bytes
LIMIT 100;

// H. Process before SMB connection
MATCH (host:Computer)-[p:STARTED_PROCESS]->(proc:Process)
MATCH (host)-[f:CONNECTED_TO]->(dst:Computer)
WHERE f.dst_port = "445"
  AND f.time >= p.time
  AND f.time <= p.time + 900
RETURN
  host.id AS host,
  proc.name AS process,
  p.parent_process_name AS parent,
  dst.id AS smb_target,
  p.time AS process_time,
  f.time AS flow_time
ORDER BY process_time
LIMIT 100;

// I. Host-to-host relationships
MATCH (src:Computer)-[f:CONNECTED_TO]->(dst:Computer)
RETURN
  src.id AS source,
  dst.id AS destination,
  count(f) AS connection_count,
  min(f.time) AS first_seen,
  max(f.time) AS last_seen
ORDER BY connection_count DESC
LIMIT 100;

// J. User-to-host relationships
MATCH (user:User)-[a:AUTH_EVENT]->(host:Computer)
RETURN
  user.id AS user,
  host.id AS host,
  count(a) AS auth_event_count,
  min(a.time) AS first_seen,
  max(a.time) AS last_seen
ORDER BY auth_event_count DESC
LIMIT 100;
