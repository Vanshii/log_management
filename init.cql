-- Create keyspace for log management
CREATE KEYSPACE IF NOT EXISTS security
WITH REPLICATION = { 
  'class': 'SimpleStrategy', 
  'replication_factor': 1 
};

-- Use the keyspace
USE security;

-- Create table for storing security logs
CREATE TABLE IF NOT EXISTS logs (
    log_id UUID PRIMARY KEY,
    timestamp TIMESTAMP,
    source_ip TEXT,
    user_id TEXT,
    log_level TEXT,
    message TEXT
);

-- Insert sample logs
INSERT INTO logs (log_id, timestamp, source_ip, user_id, log_level, message)
VALUES (uuid(), toTimestamp(now()), '192.168.1.15', 'user123', 'INFO', 'User login successful');

INSERT INTO logs (log_id, timestamp, source_ip, user_id, log_level, message)
VALUES (uuid(), toTimestamp(now()), '10.0.0.45', 'admin', 'ERROR', 'Multiple failed login attempts detected');
