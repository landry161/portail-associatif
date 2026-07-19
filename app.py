from flask import Flask,render_template, request,jsonify
from DB import *

app=Flask(__name__)

@app.route("/",methods=["GET"])
def index():
    associations=totalAsso()
    towns=AssosByTown()
    return render_template("index_one.html",associations=associations,towns=towns,nonactives=AssosNonActives(),actives=AssosActives())

@app.route("/api/users/mysearch/",methods=["GET"])
def mysearch():
    search=request.args.get("q")
    limit=int(request.args.get('limit'))
    offset=int(request.args.get('offset'))
    results=loadData(search,limit,offset)
    
    return jsonify(results)
