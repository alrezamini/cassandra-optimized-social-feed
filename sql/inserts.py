INSERT_USER = """
    INSERT INTO users (user_id, interests) 
    VALUES (?, ?)
"""

INSERT_USER_FOLLOW = """
    INSERT INTO user_follows (follower_id, author_id) 
    VALUES (?, ?)
"""

INSERT_AUTHOR_FOLLOWER = """
    INSERT INTO author_followers (author_id, follower_id) 
    VALUES (?, ?)
"""

INSERT_POST = """
    INSERT INTO posts_by_author (author_id, day_bucket, published_at, post_id, content, topic) 
    VALUES (?, ?, ?, ?, ?, ?)
"""

INSERT_IN_USER_FEED = """
    INSERT INTO user_feed (user_id, day_bucket, published_at, post_id, author_id, content, topic) 
    VALUES (?, ?, ?, ?, ?, ?, ?)
"""

SELECT_AUTHOR_FOLLOWERS = """
    SELECT follower_id FROM author_followers 
    WHERE author_id = %s
"""

SELECT_USER_FEED_48H = """
    SELECT * FROM user_feed 
    WHERE user_id = ? AND day_bucket = ? AND published_at >= ? 
"""

SELECT_USER_FOLLOWS = """
    SELECT author_id FROM user_follows 
    WHERE follower_id = ?
"""

SELECT_POSTS_BY_AUTHOR_48H = """
    SELECT * FROM posts_by_author 
    WHERE author_id = ? AND day_bucket = ? AND published_at >= ? 
"""