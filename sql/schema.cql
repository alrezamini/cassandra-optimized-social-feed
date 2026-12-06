CREATE KEYSPACE IF NOT EXISTS ravand 
WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1};

CREATE TABLE IF NOT EXISTS ravand.users (
    user_id text,
    interests set<text>,
    PRIMARY KEY ((user_id))
);

CREATE TABLE IF NOT EXISTS ravand.user_follows (
    follower_id text,
    author_id text,
    PRIMARY KEY (follower_id, author_id)
);

CREATE TABLE IF NOT EXISTS ravand.author_followers (
    author_id text,
    follower_id text,
    PRIMARY KEY (author_id, follower_id)
);

CREATE TABLE IF NOT EXISTS ravand.posts_by_author (
    author_id text,
    day_bucket date,
    published_at timestamp,
    post_id text,
    content text,
    topic text,
    PRIMARY KEY ((author_id, day_bucket), published_at, post_id)
) WITH CLUSTERING ORDER BY (published_at DESC, post_id DESC);

CREATE TABLE IF NOT EXISTS ravand.user_feed (
    user_id text,
    day_bucket date,
    published_at timestamp,
    post_id text,
    author_id text,
    content text,
    topic text,
    PRIMARY KEY ((user_id, day_bucket), published_at, post_id)
) WITH CLUSTERING ORDER BY (published_at DESC, post_id DESC);