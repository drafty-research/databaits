import generate_databaits as gendb
from ast import Try
from os import error
from typing import Dict
import pymysql, argparse, tweepy, sys, random, os
# https://realpython.com/twitter-bot-python-tweepy/

sql_insert_databait = """
    INSERT INTO Databaits 
    (idDatabait, idDatabaitTemplate, databait, columns, vals, notes, created) 
    VALUES (NULL, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP);
"""

def report_error(e):
    print('ERROR exiting...')
    print(e)
    exc_type, exc_obj, exc_tb = sys.exc_info()
    fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
    print(exc_type)
    print(fname)
    print(exc_tb.tb_lineno)

def get_env_vars():
    try:
        ENVFILE = '.twitter.api.env'
        with open(ENVFILE, 'r') as fh:
            for line in fh.readlines():
                kv = line.strip().split('=')
                k = kv[0]
                if k == 'API_KEY':
                    CONSUMER_KEY = kv[1]
                if k == 'API_SECRET_KEY':
                    CONSUMER_SECRET = kv[1]
                if k == 'ACCESS_TOKEN':
                    ACCESS_TOKEN = kv[1]
                if k == 'ACCESS_TOKEN_SECRET':
                    ACCESS_TOKEN_SECRET = kv[1]
        return CONSUMER_KEY, CONSUMER_SECRET, ACCESS_TOKEN, ACCESS_TOKEN_SECRET
    except FileNotFoundError as fnf_error:
        print(fnf_error)
        print(f'file with twitter creds cannot be located at: {ENVFILE}')
        exit()

def cleanHashTag(val):
    hashTagShortener = {
        'Massachusetts Institute of Technology': 'MIT',
        'University of California, Berkeley': 'Berkeley',
        'University of Texas at Austin': 'UniversityofTexas',
        'Pennsylvania State University': 'PennState',
        'California Institute of Technology': 'CalTech',
        'Georgia Institute of Technology': 'GeorgiaTech',
        'New York University': 'NYU',
        'North Carolina State University': 'NCState',
        'University of North Carolina at Chapel Hill': 'UNC',
        'Case Western Reserve University': 'Case Western Reserve',
        'Worcester Polytechnic Institute': 'WPI',
        'University of Massachusetts Amherst': 'UMASS',
        'University of Southern California': 'USC',
        'Rensselaer Polytechnic Institute': 'RPI',
        'University of Illinois at Urbana-Champaign': 'UofIllinois',
        'Carnegie Mellon University': 'CMU',
        'Artificial Intelligence': 'AI',
        'Human-Computer Interaction': 'HCI',
        'Comp. Bio & Bioinformatics': 'CompBio',
        'Algorithms & Complexity': 'Algorithms',
        'Embedded & Real-Time Systems': 'EmbeddedSystems',
        'Machine Learning & Data Mining': 'Machine Learning',
        'High-Performance Computing': 'HPC',
        'The Web & Information Retrieval': 'IR',
        'Programming Languages': 'PL',
        'Natural Language Processing': 'NLP'
    }
    if val in hashTagShortener:
        val = hashTagShortener[val]
    return val.replace(' at ','').replace('-','').replace(',','').replace(' ','').replace('&','').replace('.','')
def get_tweet_hashes(vals,datasetname):
    tweet_hashes = ''
    for val in vals:
        if type(val) == str and val.isnumeric() == False:
            tweet_hashes += f'#{cleanHashTag(val)} '
    return tweet_hashes + f'#{cleanHashTag(datasetname)}'

def post_tweet(sentence, vals, datasetname, idDataBait):
    try:
        # Authenticate to Twitter
        CONSUMER_KEY, CONSUMER_SECRET, ACCESS_TOKEN, ACCESS_TOKEN_SECRET = get_env_vars()
        auth = tweepy.OAuthHandler(CONSUMER_KEY, CONSUMER_SECRET)
        auth.set_access_token(ACCESS_TOKEN, ACCESS_TOKEN_SECRET)
        # Create API object
        api = tweepy.API(auth)
        #databaitsMsq = f""" Created from Drafty's current public data: drafty.cs.brown.edu/csprofessors?d={idDataBait}&src=tw"""
        databaitsMsq = f"""[source: drafty.cs.brown.edu/csprofessors?d={idDataBait}&src=tw]"""
        # Create a tweet
        tweet = f"""{sentence}\n{get_tweet_hashes(vals,datasetname)}\n{databaitsMsq}"""
        print(f'tweet:\n{tweet}')
        results = api.update_status(tweet)
        twitter_url = f"""https://twitter.com/did_you_know_cs/status/{results.id}"""
        return twitter_url
    except Exception as e:
        exc_type, exc_obj, exc_tb = sys.exc_info()
        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        print(e,exc_type, fname, exc_tb.tb_lineno)
        sys.stdout.flush()
    
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Review edit history to auto-generate DataBaits')
    parser.add_argument('--tweet', help='You must supply a message to tweet (pass arg --tweet)')
    args = parser.parse_args()
    post_tweet(args.tweet, [], gendb.config['twitter'], 1)