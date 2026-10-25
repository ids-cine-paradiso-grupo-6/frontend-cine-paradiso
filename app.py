from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

@app.route("/")
def home():
    return "HomePage de Cine Paradiso"

if __name__ == "__main__":
    app.run("127.0.0.1", port=8080,debug=True)