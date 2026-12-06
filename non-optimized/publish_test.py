from feed import FeedService

obj = FeedService()
obj.publish_posts(
    authors_list=[f'user_{x}' for x in range(2, 9)] + ['celeb_1', 'celeb_2', 'celeb_3'],
    authors_same_published={'user_6', 'celeb_1'}
)