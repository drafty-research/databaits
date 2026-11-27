import pymysql

def get_db_conn(dbname):
    with open('.db.env', 'r') as fh:
        for line in fh.readlines():
            kv = line.strip().split('=')
            k = kv[0]
            if k == 'DB_USER':
                dbuser = kv[1]
            if k == 'DB_PASSWORD':
                dbpass = kv[1]
    db = pymysql.connect(host='localhost', user=dbuser,
                         password=dbpass,
                         db=dbname, charset='utf8mb4',
                         cursorclass=pymysql.cursors.DictCursor)
    return db

def insert_new_databait(dbname, idSession, idInteractionType, idDatabaitTemplateType, idDatabaitCreateType, databait, columns, vals, idUniqueId = None):
    print('\n')
    stmtInsertDatabait = 'INSERT INTO Databaits (idInteraction, idUniqueID, idDatabaitTemplateType, idDatabaitCreateType, databait, columns, vals, notes, nextAction) VALUES (insert_interaction(%s, %s), %s, %s, %s, %s, %s, %s, %s, %s);'
    try:
        if idUniqueId == '':
            idUniqueId = None
        db = get_db_conn(dbname)
        with db.cursor() as cursor:
            cursor.execute(stmtInsertDatabait, (idSession, idInteractionType, idUniqueId, idDatabaitTemplateType, idDatabaitCreateType, databait, columns, vals, '', None))
            db.commit()
            idDatabait = cursor.lastrowid
            cursor.close()
            return idDatabait
    except Exception as e:
        print(f"insert_new_databait error '{e}' ")

def insert_new_tweet(dbname, idSession, idInteractionType, idDatabait, url):
    stmtInsertDatabaitTweet = 'INSERT INTO DatabaitTweet (idInteraction, idDatabait, url, likes, retweets, nextAction) VALUES (insert_interaction(%s,%s), %s, %s, %s, %s, %s);'
    try:
        db = get_db_conn(dbname)
        with db.cursor() as cursor:
            cursor.execute(stmtInsertDatabaitTweet, (idSession, idInteractionType, idDatabait, url, None, None, None))
            db.commit()
    except Exception as e:
        print(f"insert_new_tweet error '{e}' ")
