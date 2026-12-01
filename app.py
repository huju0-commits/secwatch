from flask import Flask
from db import init_db

app = Flask(__name__)

@app.route("/")
def index():
    return "SecWatch 서버가 정상적으로 실행되었습니다."

if __name__=="__main__":
    init_db()
    app.run(debug=True)

    