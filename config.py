CASSANDRA_HOST = '127.0.0.1'
CASSANDRA_KEYSPACE = 'ravand'

CELEBRITY_AUTHORS = {f"celeb_{c}" for c in range(1, 6)}
TOPICS = (
    'sports',
    'technology',
    'gaming',
    'travel'
)
TOPICS_WEIGHT = [10, 30, 10, 30]

TOPIC_SCORE = 10.0
FRESHNESS_FACTOR = 0.1
