from db_connect import get_db_session
from cassandra.concurrent import execute_concurrent_with_args
from sql.inserts import (
    INSERT_USER_FOLLOW,
    INSERT_AUTHOR_FOLLOWER,
)

def gen_follows():
    with get_db_session() as session:

        follows_data = [
            ("user_1", "user_2"),
            ("user_1", "user_3"),
            ("user_1", "user_4"),
            ("user_1", "user_5"),
            ("user_1", "user_6"),
            ("user_1", "user_7"),
            ("user_1", "user_8"),
            ("user_1", "celeb_1"),
            ("user_1", "celeb_2"),
            ("user_1", "celeb_3"),
            
            ("user_2", "user_1"),
            ("user_2", "user_3"),
            ("user_2", "user_4"),
            ("user_2", "user_5"),
            ("user_2", "celeb_1"),
            ("user_2", "celeb_2"),
            ("user_2", "celeb_3"),
        ]


        user_follow_stmt = session.prepare(
            INSERT_USER_FOLLOW
        )
        insert_author_follower = session.prepare(
            INSERT_AUTHOR_FOLLOWER
        )

        execute_concurrent_with_args(
            session,
            user_follow_stmt,
            follows_data,
            concurrency=10
        )

        reversed_data = [(author, follower) for follower, author in follows_data]
        execute_concurrent_with_args(
            session,
            insert_author_follower,
            reversed_data,
            concurrency=10
        )

if __name__ == "__main__":
    gen_follows()