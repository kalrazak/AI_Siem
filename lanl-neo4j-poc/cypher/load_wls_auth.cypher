LOAD CSV WITH HEADERS FROM 'file:///wls_auth_sample.csv' AS row
WITH row
WHERE row.user IS NOT NULL AND row.user <> ""
MERGE (u:User {id: row.user})
MERGE (host:Computer {id: row.host})
CREATE (u)-[:AUTH_EVENT {
  time: toInteger(row.time),
  event_id: row.event_id,
  domain: row.domain,
  source: row.source,
  destination: row.destination,
  logon_type: row.logon_type,
  auth_package: row.auth_package,
  status: row.status,
  logon_id: row.logon_id
}]->(host);
