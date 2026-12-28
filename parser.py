#this file is neede to read and normalize all the file the user give us
import io
import csv
import pdfplumber
from datetime import datetime
from flask import Flask, flash, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash


from database import *
from helpers import *

#reading the file and transform it into text


def csv_to_dict(file, lenguage = "en"):
    if lenguage == "en":
        text = file.read().decode("utf-8")
        #use the text from text to create a sort of file
        stream = io.StringIO(text)
        reader = csv.DictReader(stream)
    
    else:
        text = file.read().decode("utf-8-sig")
        stream = io.StringIO(text)
        reader = csv.DictReader(stream, delimiter=";")
    
    reader = list(reader)
    return reader



#dict variable into normalized dict file
def dict_to_dict(dicts, lenguage):
    
    keys = list(dicts[0].keys())

    if keys == []:
        return False

    date_list = ["data", "data operazione", "data contabile", "data movimento", "data transazione", "data pagamento", 
    "data registrazione", "data valuta", "date", "transaction date", "booking date", "posting date", "value date", 
    "operation date", "timestamp", "created at", "started date", "data di inizio"]

    type_list = ["tipo", "tipologia", "tipo operazione", "tipo movimento", "tipo transazione", 
    "modalita", "modalità", "metodo", "metodo di pagamento", "canale", "type", "transaction type", 
    "operation type", "payment type", "payment method", "method", "category type", "category", "categoria"]

    import_list = ["importo", "importo in euro", "importo eur", "importo (€)", "ammontare", "valore", "totale", 
    "saldo movimento", "addebito", "accredito", "entrata", "uscita", "entrate", "uscite", "dare", "avere", 
    "amount", "amount (eur)", "value", "total", "price", "debit", "credit", "importo in euro"]

    description_list = ["descrizione", "dettagli", "dettaglio", "causale", "causale operazione", "descrizione operazione", 
    "descrizione movimento", "beneficiario", "ordinante", "esercente", "negozio", "note", "oggetto", "riferimento", 
    "description", "details", "detail", "memo", "narrative", "reference", "merchant", "payee", "concept", "particulars", 
    "notes"]

    #used AI to get all the list above this comment.
    operations = []

    for dict in dicts:
        operation = {
            "datetime" : "",
            "type" : "",
            "import" : "",
            "description" : ""
        }
        #take the value in the csv file and putting them in the write dict
        for i in range(len(keys)):
            if keys[i].strip().lower() in date_list and operation["datetime"] == "":
                datetime = normalize_date(dict[keys[i]])
                if datetime is False:
                    return False
                operation["datetime"] = datetime
            elif keys[i].strip().lower() in type_list and operation["type"] == "":
                type = dict[keys[i]]
                operation["type"] = type
            elif keys[i].strip().lower() in import_list and operation["import"] == "":
                imp = normalize_import(dict[keys[i]])
                if imp is False:
                    return False
                operation["import"] = imp
            elif keys[i].strip().lower() in description_list and operation["description"] == "":
                description = dict[keys[i]]
                operation["description"] = description
            
        operations.append(operation)
        
    return operations


def normalize_import(imp):

    if not imp:
        return False
    if len(imp) > 2:

        if imp[-3] == ".":
            imp = imp.replace(",", "")
        elif imp[-3] == ",":
            imp = imp.replace(".", "").replace(",", ".")
    
    imp = round(float(imp),2)
    return imp



def normalize_date(date):
    formati = ["%d/%m/%Y","%d-%m-%Y", "%Y-%m-%d", "%Y/%m/%d", 
    "%d/%m/%Y %H:%M:%S", "%d-%m-%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d-%m-%Y %H:%M", 
    "%Y/%m/%d %H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M", "%Y-%m-%d %H:%M",
    "%m-%d-%Y %H:%M:%S", "%m-%d-%Y", "%m-%d-%Y %H:%M", "%m/%d/%Y %H:%M:%S", "%m/%d/%Y", "%m/%d/%Y %H:%M"]
    if not date:
        return False
    date = date.strip()
    for fmt in formati:
        try:
            date = datetime.strptime(date, fmt)
            date = date.strftime("%Y-%m-%d")
            return date
        except ValueError:
            continue
    return False

#used AI to help me with the normalize_date()