import random
from db_connect import get_db_session
from cassandra.concurrent import execute_concurrent_with_args
from sql.inserts import INSERT_USER
from config import TOPICS

def gen_user():
    with get_db_session() as session:
        users_data = [
            (f"user_{usr_num}", set(random.sample(TOPICS, random.randint(1, 3))))\
                for usr_num in range(3, 13)
        ]
        users_data.append(
            ("user_1", {'technology'}),
        )
        users_data.append(
            ("user_2", {'travel'}),
        )
        celebrities_data = [
                (f"celeb_{usr_num}", set(random.sample(TOPICS, random.randint(1, 3))))
                for usr_num in range(1, 6)
        ]
        users_data += celebrities_data
        
        insert_user_stmt = session.prepare(INSERT_USER)
        execute_concurrent_with_args(
            session,
            insert_user_stmt,
            users_data,
            concurrency=10,
        )

if __name__ == "__main__":
    gen_user()