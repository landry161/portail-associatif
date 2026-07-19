from flask import Flask
import psycopg2
import json
from sqlalchemy import create_engine,text
import redis

myCache=redis.Redis("localhost",port=6379,db=0,decode_responses=True)

engine = create_engine(f"postgresql+psycopg2://postgres:5432@localhost:5432/portailasso")
myCache=redis.Redis("localhost",port=6379,db=0,decode_responses=True)
app=Flask(__name__)

def testConnection(termSearch,perPage,offSet):
    with engine.connect() as cx:
        query=cx.execute(text("SELECT * FROM final_table WHERE titre ILIKE :termSearch ORDER BY id ASC LIMIT :per_page OFFSET :offset"),{"termSearch":termSearch,"per_page":perPage,"offset":offSet})

        return query.fetchall()

#Liste des premiers élements
def firstElements():
    global engine
    firsts=[]
    with engine.connect() as cnx:
        query=cnx.execute(text("SELECT id,id_ex,titre,adresse,codepostal,objet,commune,mise_a_jour,site_web,date_publication,date_created FROM final_table limit 50"))

        for res in query.fetchall():
            firsts.append({"id":res[0],"id_ex":res[1],"titre":res[2],"adresse":res[3],"codepostal":res[4],"objet":res[5],"commune":res[6],"miseajour":res[7],"siteweb":res[8],"datepublication":res[9],"datecreation":res[10]})
       
    return firsts

#Villes
def AssosByTown():
    result=0
    global engine
    global myCache

    if myCache.get("towns") is not None:
        return myCache.get("towns")

    with engine.connect() as conn:
        rnaTotal=conn.execute(text("SELECT COUNT(DISTINCT(commune)) as total FROM final_table"))
        for r in rnaTotal:
            result=r[0]
   
    #Initialisation du cache
    setCache("towns",int(result))
    return result

#Associations non actives
def AssosNonActives():
    result=0
    global myCache
    global engine


    if myCache.get("nonactive") is not None:

        return myCache.get("nonactive")
   
    with engine.connect() as cnx:
        query=cnx.execute(text("SELECT count(*) FROM final_table WHERE date_dissolution='0001-01-01'"))
        for res in query:
            result=res[0]
   
    setCache("nonactive",int(result))
    return result


#Association actives
def AssosActives():
    result=0
    global myCache
    global engine


    if myCache.get("actives") is not None:
        return myCache.get("actives")
   
    with engine.connect() as cnx:
        query=cnx.execute(text("SELECT count(*) FROM final_table WHERE date_dissolution!='0001-01-01'"))
        for res in query:
            result=res[0]
   
    setCache("actives",int(result))
    return result


#Total des associations
def totalAsso():
    result=0
    global engine
    global myCache

    if myCache.get("total") is not None:
        return myCache.get("total")

    with engine.connect() as conn:
        rnaTotal=conn.execute(text("SELECT COUNT(*) FROM final_table"))
        for r in rnaTotal:
            result=r[0]
   
    #Initialisation du cache
    setCache("total",int(result))
    return result

#Set Cache
def setCache(key,value):
    global myCache

    myCache.set(key,value)


#Obtention du cache selon la clé
def getCache(value):
    global myCache

    return myCache.get(value)

def loadData(termSearch,perPage,offSet):
    connection = psycopg2.connect(database="portailasso",host="127.0.0.1",user="postgres",password="5432",port=5432)
    cursor=connection.cursor()
    final=[]
    res=[]
    with cursor as cr:
        cr.itersize=50
        query="select id, titre, adresse, codepostal, objet, commune, mise_a_jour, site_web, date_publication, observation, date_created, date_dissolution from final_table where titre ilike %s LIMIT %s OFFSET %s"
        cr.execute(query,(termSearch,perPage,offSet))


        for r in cr:
            res.append({"id":r[0],"titre":r[1],"adresse":r[2],"codepostal":r[3],"objet":r[4],"commune":r[5],"mise_a_jour":r[6],"site_web":r[7],"date_publication":r[8],"observation":r[9],"date_created":r[10],"date_dissolution":r[11]})
   
    final.append({"items":res})
    final.append({"offset":offSet})
    return final


if __name__=='__main__':
    print("")

