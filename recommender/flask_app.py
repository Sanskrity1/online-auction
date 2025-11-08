from flask import Flask, jsonify
from flask_cors import CORS
from recommender import recommend_for_user

app = Flask(__name__)
CORS(app)

@app.route('/recommend/<user_id>')
def recommend(user_id):
    recs = recommend_for_user(user_id, top_n=5)
    return jsonify(recs.to_dict(orient='records'))

if __name__ == "__main__":
    app.run(port=5000)
