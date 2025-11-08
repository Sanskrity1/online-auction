import json
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.cluster import KMeans

with open("extracted_data/auctions.json", "r", encoding="utf-8") as f:
    auctions = json.load(f)

with open("extracted_data/bids.json", "r", encoding="utf-8") as f:
    bids = json.load(f)

bid_counts = {}
for bid in bids:
    auction_id = bid['auctionItem']
    bid_counts[auction_id] = bid_counts.get(auction_id, 0) + 1

auctions_df = pd.DataFrame(auctions)
auctions_df['num_bids'] = auctions_df['_id'].apply(lambda x: bid_counts.get(x, 0))

if 'category' in auctions_df.columns:
    le = LabelEncoder()
    auctions_df['category_encoded'] = le.fit_transform(auctions_df['category'])
else:
    auctions_df['category_encoded'] = 0

features = ['num_bids', 'category_encoded']
if 'startingPrice' in auctions_df.columns:
    features.append('startingPrice')
X = auctions_df[features].fillna(0)

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

k = 3  
kmeans = KMeans(n_clusters=k, random_state=42)
auctions_df['cluster'] = kmeans.fit_predict(X_scaled)

bids_df = pd.DataFrame(bids)

def recommend_for_user(user_id, top_n=5):
    user_bids = bids_df[bids_df['bidder'].apply(lambda x: x['id'] == user_id)]
    
    if user_bids.empty:
        recommendations = auctions_df.sort_values('num_bids', ascending=False).head(top_n)
        return recommendations

    last_auction_id = user_bids.iloc[-1]['auctionItem']

    user_cluster = auctions_df.loc[auctions_df['_id'] == last_auction_id, 'cluster'].values[0]

    main_cluster_auctions = auctions_df[auctions_df['cluster'] == user_cluster]

    other_clusters = auctions_df[auctions_df['cluster'] != user_cluster]
    combined = pd.concat([main_cluster_auctions, other_clusters]).drop_duplicates('_id')
    combined_sorted = combined.sort_values('num_bids', ascending=False)

    return combined_sorted.head(top_n)

example_user_id = bids[-1]['bidder']['id']  
recommended_auctions = recommend_for_user(example_user_id, top_n=5)

print(f"Recommended auctions for the user (based on cluster):\n")
for _, row in recommended_auctions.iterrows():
    print(f"- {row.get('title','Unknown')} (Category: {row.get('category','Unknown')}, Bids: {row.get('num_bids')})")
