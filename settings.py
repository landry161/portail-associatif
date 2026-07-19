import string
import random
import os
from tqdm import tqdm
import requests
import pandas as pd
from myconstants import *
from zipfile import ZipFile
from sqlalchemy import create_engine


engine=create_engine(f"postgresql+psycopg2://postgres:5432@localhost:5432/portailasso")

#Insertion des fichies CSV en base(waldec)
def insertWaldecFilesIntoDB():
    #Récupération des fichiers dans le dossiers
    filesWaldec=os.listdir(CSV_FOLDER)

    for file in filesWaldec:
        if file.endswith(".csv"):
            if "rna_waldec" in file:
                myType={"id":str,"id_ex":str,"titre":str,"adrg_libvoie":str,"adrg_codepostal":str,"objet":str,"adrg_achemine":str,"maj_time":str,"siteweb":str,"date_publi":str,"observation":str,"date_creat":str,"date_disso":str}
                myWaldecCSV=pd.read_csv(CSV_FOLDER+str(file),sep=";",encoding="utf-8-sig",low_memory=False,dtype=myType)
                
                #On récupère des colonnes spécifiques
                myWaldecCSV=myWaldecCSV[["id","id_ex","titre","adrg_libvoie","adrg_codepostal","objet","adrg_achemine","maj_time","siteweb","date_publi","observation","date_creat","date_disso"]]
                
                #On définit des valeurs par defaut pour les colonnes nulles
                myWaldecCSV.fillna("Non défini",inplace=True)
                
                myWaldecCSV.columns=myWaldecCSV.columns.str.lower()
                
                myWaldecCSV=myWaldecCSV.rename(columns={"adrg_libvoie":"adresse","adrg_codepostal":"codepostal","adrg_achemine":"commune","maj_time":"mise_a_jour","siteweb":"site_web","date_publi":"date_publication","date_creat":"date_created","date_disso":"date_dissolution"})
                
                myWaldecCSV.to_sql("final_table",engine,if_exists="append",index=False)
                
                print(f"Fichier {file} sauvegardé avec succès ")


#Insertion des fichier csv Import en base
def insertImportFilesIntoDB():
    filesImport=os.listdir(CSV_FOLDER)

    for file in filesImport:
        if file.endswith(".csv"):
            if "rna_import" in file:
                dtype={"id":str,"id_ex":str,"titre":str,"adr1":str,"adrs_codepostal":str,"objet":str,"libcom":str,"maj_time":str,"siteweb":str,"date_publi":str,"observation":str,"date_creat":str}
                myImportCSV=pd.read_csv(CSV_FOLDER+str(file),sep=";",low_memory=False,dtype=dtype)

                myImportCSV=myImportCSV[["id","id_ex","titre","adr1","adrs_codepostal","objet","libcom","maj_time","siteweb","date_publi","observation","date_creat"]]

                #Ajout de la nouvelle colonne
                myImportCSV["date_disso"]="0001-01-01"
                myImportCSV.fillna("Non défini",inplace=True)

                myImportCSV.columns=myImportCSV.columns.str.lower()
                myImportCSV=myImportCSV.rename(columns={"adr1":"adresse","adrs_codepostal":"codepostal","libcom":"commune","maj_time":"mise_a_jour","siteweb":"site_web","date_publi":"date_publication","date_creat":"date_created","date_disso":"date_dissolution"})
                myImportCSV.to_sql("final_table",engine,if_exists="append",index=False)
                print(f"Fichier {file} sauvegardé avec succès")

#Démarrage du téléchargement
def startDownloadZipFiles():
    print("Downloading...")
    for link in MYLINKS:
        response=requests.get(link,stream=True)
        mySize=int(response.headers.get("content-length",0))
        fullPath=ZIP_FOLDER+str(generateFileName())

        with open(fullPath,"wb") as file:
            with tqdm(total=mySize,unit="B",unit_scale=True,desc=fullPath) as progress:
                for chk in response.iter_content(chunk_size=512):
                    file.write(chk)
                    progress.update(len(chk))
    print(f"Téléchargement effectué")
    unZipFiles()


def unZipFiles():
    print("Décompression des archives")
    myFiles=os.listdir(ZIP_FOLDER)

    for f in myFiles:
        if f.endswith(".zip"):
            with ZipFile(ZIP_FOLDER+str(f),"r") as zFile:
                for myZipFile in tqdm(zFile.infolist(),desc=ZIP_FOLDER+str(f)):
                    zFile.extract(myZipFile,CSV_FOLDER)

def generateFileName():
    defaultString=string.ascii_letters+string.digits
    return "".join(random.choice(defaultString) for _ in range(random.randint(8,len(defaultString))))+".zip"


if __name__=="__main__":
    startDownloadZipFiles()
    insertWaldecFilesIntoDB()
    insertImportFilesIntoDB()





