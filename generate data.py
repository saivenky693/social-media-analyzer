import pandas as pd
import random
from datetime import datetime, timedelta

random.seed(42)
platforms = ['Instagram','YouTube','LinkedIn','Twitter']
types = ['Reel','Video','Image','Carousel','Text']
cats = ['Education','Entertainment','Tech','Lifestyle','Business']

rows = []
start = datetime(2025, 1, 1)
for i in range(1, 121):
    likes = random.randint(50, 5000)
    comments = random.randint(5, 500)
    shares = random.randint(5, 800)
    impressions = random.randint(1000, 50000)
    reach = int(impressions * 0.8)
    followers = random.randint(1000, 20000)
    rows.append({
        'post_id': i,
        'platform': random.choice(platforms),
        'post_type': random.choice(types),
        'content_category': random.choice(cats),
        'posted_at': (start + timedelta(days=i)).strftime('%Y-%m-%d'),
        'caption': 'Sample post about ' + random.choice(cats),
        'likes': likes,
        'comments': comments,
        'shares': shares,
        'impressions': impressions,
        'reach': reach,
        'engagement_rate': round((likes+comments+shares)/reach*100, 2),
        'followers': followers
    })

df = pd.DataFrame(rows)
df.to_csv('social_posts.csv', index=False)
print("Done! Created social_posts.csv with", len(df), "rows")