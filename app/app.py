from flask import Flask , request , jsonify
from pymongo import MongoClient
from datetime import datetime
from pymongo.errors import PyMongoError
import os
# import time

app = Flask(__name__)

#mongodb coonection

MONGODB_URI = os.getenv(
    "MONGODB_URI",
    "mongodb://localhost:27017/"
)

client = MongoClient(MONGODB_URI ,
                     serverSelectionTimeoutMs = 5000
                     )


db = client.flask_db
collection = db.data

#Home api - endpoint 

@app.route("/" , methods = ["GET"])
def index():
        return (
            f"welcome to the flask app ! "
            f"The cureent time is : {datetime.now()}"
        )

#db
@app.route("/data", methods=["GET", "POST"])
def data():

        try:
                if request.method == "POST":
                        document = request.get_json(silent=True)

                        if not isinstance(document , dict) or not document:
                                return jsonify({"error" : "Valid Json object required"}),400 

                        collection.insert_one(document)

                        return jsonify({
                                "status" : "Data Inserted"
                        }) ,  201

                documents = list(
                        collection.find({} , {"_id" : 0})
                )
                return jsonify(documents) , 200
        except PyMongoError:
            app.logger.exception("mongo operation failed")

            return jsonify({
                   "error" : "Db operation failed"
            }),500

# testing part for locally

# @app.route("/load", methods=["GET"])
# def load_test():
#     # generate CPU load for 8 seconds
#     end_time = time.time() + 8

#     while time.time() < end_time:
#         pass

#     return jsonify({"message": "Load test completed"}), 200



if __name__ == "__main__":
    app.run(host="0.0.0.0", 
            port=int(os.getenv("PORT" , 5000)))

    