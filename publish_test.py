# from feed import FeedService

# obj = FeedService()
# obj.publish_posts(
#     authors_list=[f'user_{x}' for x in range(2, 9)] + ['celeb_1', 'celeb_2', 'celeb_3'],
#     authors_same_published={'user_6', 'celeb_1'}
# )



from cassandra.concurrent import execute_concurrent_with_args
from db_connect import get_db_session
from sql.inserts import INSERT_POST
from datetime import datetime, timedelta
import uuid
import random

def generate_bulk_posts_fast():
    with get_db_session() as session:
        insert_stmt = session.prepare(INSERT_POST)
        now = datetime.now()
        
        posts_data = []
        
        for i in range(100_000):
            pub_time = now - timedelta(hours=random.uniform(0, 48))
            
            post_id = str(uuid.uuid4())
            posts_data.append(
                (
                    random.choice(['celeb_1', 'celeb_2', 'celeb_3']),
                    pub_time.date(),
                    pub_time, post_id,
                    f"Bulk Post {i}", "technology"
                )
            )
            
        print(f"{len(posts_data)} posts generated in memory. Inserting to DB...")
        
        execute_concurrent_with_args(
            session, 
            insert_stmt, 
            posts_data, 
            concurrency=100
        )

if __name__ == "__main__":
    generate_bulk_posts_fast()