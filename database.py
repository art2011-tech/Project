import sqlite3
from flask import Flask,g,request,session
import psycopg2
import bcrypt



app=Flask(__name__)

app.secret_key = 'BAD_SECRET_KEY'

connect = psycopg2.connect(
    database="expense_tracker",
    user="postgres",
    password="artem09062011",
    host="localhost",
    port="5432")


cursor = connect.cursor()

cursor.execute("""
     CREATE TABLE IF NOT EXISTS Users (
     id SERIAL PRIMARY KEY,
     username TEXT,
     password TEXT,
     email TEXT 
 )
 """)

cursor.execute("""
     CREATE TABLE IF NOT EXISTS Expenses (
     id SERIAL PRIMARY KEY,
     username TEXT,
     amount INTEGER,
     category TEXT 
 )
 """)


def get_db():
    db= psycopg2.connect(
        database="expense_tracker",
        user="postgres",
        password="artem09062011",
        host="localhost",
        port="5432")
    
    cursor=db.cursor()
    return db,cursor



connect.commit()
connect.close()

