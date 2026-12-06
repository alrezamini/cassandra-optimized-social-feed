from contextlib import contextmanager
from cassandra.cluster import Cluster
from config import (
    CASSANDRA_HOST,
    CASSANDRA_KEYSPACE,
)

@contextmanager
def get_db_session():
    cluster = None
    session = None
    try:
        cluster = Cluster([CASSANDRA_HOST])
        session = cluster.connect(CASSANDRA_KEYSPACE)
        yield session
    except Exception as e:
        print(f"Error While Connecting To Server: {e}")
        raise
    finally:
        if session is not None:
            session.shutdown()
        if cluster is not None:
            cluster.shutdown()