LOAD CSV WITH HEADERS FROM 'file:///wls_process_sample.csv' AS row
WITH row
WHERE row.host IS NOT NULL AND row.host <> ""
MERGE (host:Computer {id: row.host})
MERGE (u:User {id: row.user})
MERGE (p:Process {name: row.process_name})
CREATE (host)-[:STARTED_PROCESS {
  time: toInteger(row.time),
  event_id: row.event_id,
  user: row.user,
  domain: row.domain,
  process_id: row.process_id,
  parent_process_name: row.parent_process_name,
  parent_process_id: row.parent_process_id,
  logon_id: row.logon_id
}]->(p);
