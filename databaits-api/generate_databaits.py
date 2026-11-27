from numpy import empty
import numpy as np
import database as db
import auto_post_twitter as twt
import create_sentences as sent
import calculate_statistics as calc
import pandas as pd 
import sys, io, requests, os, argparse, random

#dbtypes = [1,2,3,4,5,6,7,8,9,10]
dbtypes = [1,2,3,4,5,6,7,9,10] 
# there are only 3 possibilities when generating type 8

# DEFAULTS FOR CS PROFESSORS
config = {
    'csv_location':'data/professors.csv',
    'entry_phrase': 'CS professors',
    'database': 'csprofessors',
    'twitter': 'CompSci',
    'pronoun':'who',
    'column_phrase': {
        'University': ['were hired', 'by'], 
        'SubField': ['specialized', 'in'],
        'Bachelors': [f'''got their Bachelor's degrees''', 'at', 'university'],
        'Doctorate': [f'''got their Doctorate degrees''', 'at', 'university'],
    },
    'column_descriptor': {
        'University': 'university', 
        'Bachelors': 'university',
        'Doctorate': 'university',
    },
    'time_column': 'JoinYear',
    'time_range' : 30,
    'historical_events': [
        ['the iPhone was released','2007'],
        ['chess legend Garry Kasparov was beaten by a supercomputer','1996'],
        ['the official birthday of the Internet','1983'],
        ['Google launched','1998'],
        ['Steve Jobs accounced the iPad','2010'],
        ['Napster released','1999'],
        ['a Bitcoin was worth 10K','2017'],
        ['the mother of all demos','1968'],
        ['Robert Noyce invented the first microchips','1959'],
        ['Tim Berners-Lee wrote the first website','1990'],
        ['Atari released Pong','1972'],
        ['the first email was sent','1971'],
        ['Linux was released','1991'],
        ['Windows 1 was released','1985'],
        ['GitHub was founded','2008'],
        ['IBM launched a PC','1981'],
        ['ARPANET was created','1969'],
        ['the Rasberry Pi computer was released','2012'],
        ['Edward Snowden copied confidential documents','2013'],
        ['HTML5 was announced','2014']
    ],
    'selected_column': 'University',
    'fields': {
        'University': ['Northeastern University', 'Brown University', 'Harvard University'],
        'SubField': ['Artificial Intelligence', 'Software Engineering', 'Databases'],
        'Doctorate': ['Harvard University','Brown University', 'Northeastern University'],
        'JoinYear': ['1980','1995','2010']
    }
}

config['fields'] = {
        'University': ['Carnegie Mellon University', 'University of Toronto', 'Harvard University'],
        'SubField': ['Human-Computer Interaction', 'Software Engineering', 'Databases'],
        'Doctorate': ['University of Toronto','Brown University', 'Northeastern University'],
        'JoinYear': ['1999','2000','2020']
    }

# datastructure to return generated databaits
databaits = {}
debug = True

def update_config_fields(new_fields):
    if new_fields is not None:
        config['fields'] = new_fields['fields']
    return config

def get_column_descriptor(column_name):
    if column_name in config['column_descriptor']:
        return config['column_descriptor'][column_name]
    else:
        return False

def clean_year(year):
    return str(year).split('.')[0]

def get_historical_event():
    historical_event = random.choice(config['historical_events'])
    return historical_event[0],int(historical_event[1])

def printError(exception, exc_type, fname, tb_lineno):
    if debug:
        print('\n### Error')
        print(exception)
        print(exc_type, fname, tb_lineno)
        print('#######\n')

def get_csv_file(file):
    # DRAFTY_ENDPOINT = "http://drafty.cs.brown.edu/data/csv/csprofessors/csprofessors_93318b344889ccef41d46b5f83d63de5"
    try:
        data = requests.get(file).content
        return pd.read_csv(io.StringIO(data.decode('utf-8')))
    except Exception as e:
        # if connection is broken, load the backup file from disk
        try:
            return pd.read_csv(file)
        except Exception as e:
            print('ERROR: trying to find and load csv file ')
            print(e)

databait_fail_msg = 'Sorry we were not able to create a databait for your data. :( Please try again with different choices (fields, columns, values, etc.).'
def check_databait(databaits):
    if len(databaits) == 0:
        return [databait_fail_msg]
    else:
        return databaits

def convert_list(listvals):
    if listvals is empty:
        return ''
    else:
        return "|".join(listvals)

def update_fields_with_dict2(config,values):
    for col,value in values.items():
        if pd.isna(value) == False and value != '' and value is not empty:
            if col in config['fields']:
                config['fields'][col].append(value)
            else:
                config['fields'][col] = [value]
    return config

def update_config(config, col, value):
    if pd.isna(value) == False and value != '' and value is not empty:
        if col in config['fields']:
            config['fields'][col].append(value)
        else:
            config['fields'][col] = [value]
    return config

def update_fields_with_dict(config,values):
    for col,value in values.items():
        if type(value) == list:
            for val in value:
                config = update_config(config, col, val)
        else:
            config = update_config(config, col, value)
    return config

def update_fields_with_random_rows(config, df, N = 3):
    df = df.sample(N) # CMU + MIT show up a lot!
    # convert float to int
    if config['time_column']:
        time_column = config['time_column']
         # Preprocess data to remove NaN and non-numeric time column (year) values
        df = df.dropna(subset=[time_column])
        df[time_column] = df[time_column].apply(int)
    # get and update candidate values
    for index, row in df.iterrows():
        for col in df.columns.drop('UniqueId'):
            value = row[col]
            if pd.isna(value) and value != '' and value is not empty:
                pass
            else:
                if col in config['fields']:
                    config['fields'][col].append(value)
                else:
                    config['fields'][col] = [value]
    return config

def update_fields_with_random_unique_vals_from_cols(config, df, N = 3):
    # get random unique valyes from the columns
    for col in df.columns.drop('UniqueId'):
        randVals = np.random.choice(df[col].unique(), size=N)
        for value in randVals:
            if pd.isna(value) == False and value != '' and value is not empty:
                if col in config['fields']:
                    config['fields'][col].append(value)
                else:
                    config['fields'][col] = [value]
    return config

def removeFullName(df):
    csProfsFullName = 'FullName'
    if csProfsFullName in df:
        df = df.drop([csProfsFullName], axis=1)
    return df

def create_random_databait_type(config,df):
    idDatabaitTemplateType = random.choice(dbtypes) # swbreadcrumb
    function_name = 'generate_databait'
    databaits = eval(function_name + str(idDatabaitTemplateType))(config,df)
    return databaits, idDatabaitTemplateType

def get_random_databait(idSession = 2 , idInteractionType = 36, idDatabaitCreateType = 9, config=config, df=get_csv_file(config['csv_location'])):
    databaits = []
    df = removeFullName(df)

    config['fields'] = {}
    config = update_fields_with_random_unique_vals_from_cols(config, df)
    #print(config['fields'])

    databaitFound = False
    attempts = 10
    i = 0
    while i <= attempts:
        try:
            i += 1
            databaits, idDatabaitTemplateType = create_random_databait_type(config,df)
            if databaits[0] != databait_fail_msg:
                sentence = databaits[0]['sentence']
                columns = convert_list(databaits[0]['columns'])
                vals = convert_list(databaits[0]['labels'])
                idDatabait = db.insert_new_databait(config['database'],idSession,idInteractionType,idDatabaitTemplateType,idDatabaitCreateType,sentence,columns,vals)
                databaits[0]['idDatabait'] = idDatabait
                #print(f""" Attempt {i} type {idDatabaitTemplateType}""")
                databaits = [databaits[0]]
                databaitFound = True
                break
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            #print(f""" Error Attempt {i} """)
            printError(e,exc_type, fname, exc_tb.tb_lineno)
    if databaitFound:
        return databaits
    else:
        return [databait_fail_msg]

def list_check(vals):  
    if isinstance(vals, list):
        return vals
    else:
        return [vals]

def checkMatch(a, b):
    a_set = set(list_check(a))
    b_set = set(list_check(b))
    if (a_set & b_set):
        return True 
    else:
        return False

# either contains the value in a label
# or, a datatype of the same type using random values
def get_similar_databait(idSession, idInteractionType, idDatabaitCreateType, idUniqueId, value, rowValues, config=config,df=get_csv_file(config['csv_location'])):
    databaits = []
    df_source = df.copy(deep=True)
    df = removeFullName(df) 
    config['fields'] = {}

    # update config with rowValues
    config = update_fields_with_dict(config, rowValues)

    # add another random row
    #config = update_fields_with_random_rows(config, df, N = 1)
    config = update_fields_with_random_unique_vals_from_cols(config, df, N = 3)

    # generate random databait
    databaitFound = False
    attempts = 10
    i = 0
    while i <= attempts:
        try:
            i += 1
            #print(f"""\nAttempt {i} """)
            databaits, idDatabaitTemplateType = create_random_databait_type(config,df_source)
            #print(f'   idDatabaitTemplateType {idDatabaitTemplateType}')
            if databaits[0] != databait_fail_msg:
                for databait in databaits:
                    labels = databait['labels']
                    # prep values to check
                    values_to_check = []
                    for val in rowValues.values():
                        if type(val) == list:
                            values_to_check += val
                        else:
                            values_to_check.append(val)
                    if len(databait['labels']) == 0 or checkMatch(labels, values_to_check):
                        sentence = databait['sentence']
                        columns = convert_list(databait['columns'])
                        vals = convert_list(labels)
                        idDatabait = db.insert_new_databait(config['database'],idSession,idInteractionType,idDatabaitTemplateType,idDatabaitCreateType,sentence,columns,vals,idUniqueId)
                        databait['idDatabait'] = idDatabait
                        databaits = [databait]
                        databaitFound = True
                        #print(databait)
                        return databaits
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            #print(f""" Error Attempt {i} """)
            printError(e,exc_type, fname, exc_tb.tb_lineno)
    # check that a value from rowValues is in labels array
    if databaitFound:
        return databaits
    else:
        # maybe call random databait?
        return [databait_fail_msg]

def get_all_databaits(config=config,df=get_csv_file(config['csv_location'])):
    databaits = {}
    databaits[1]  = generate_databait1(config,df)
    databaits[2]  = generate_databait2(config,df)
    databaits[3]  = generate_databait3(config,df)
    databaits[4]  = generate_databait4(config,df)
    databaits[5]  = generate_databait5(config,df)
    databaits[6]  = generate_databait6(config,df)
    databaits[7]  = generate_databait7(config,df)
    databaits[8]  = generate_databait8(config,df)
    databaits[9]  = generate_databait9(config,df)
    databaits[10] = generate_databait10(config,df)
    return check_databait(databaits)

def generate_databait1(config=config,df=get_csv_file(config['csv_location'])):
    # Type 1  
    try:
        databaits = []
        for label_column, labels in config['fields'].items():
            for label in labels:
                stats = calc.generate_databait_1(df, label_column, label, config['time_column'])
                dbsent = sent.create_setence_1(stats, config['entry_phrase'], config['pronoun'], config['column_phrase'])
                labels   = [label]
                columns = [label_column]
                candidate_values = {label_column:[label]}
                databaits.append({"labels":labels,"columns":columns,"sentence":dbsent,"candidate_values":candidate_values})
    except Exception as e:
        exc_type, exc_obj, exc_tb = sys.exc_info()
        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        printError(e,exc_type, fname, exc_tb.tb_lineno)
    finally:
        return check_databait(databaits)

def generate_databait2(config=config,df=get_csv_file(config['csv_location'])):
    # Type 2
    try:
        databaits = []
        for label_column, labels in config['fields'].items():
            if len(labels) >= 2:
                labels_rand = random.sample(labels, 2)
                stats = calc.generate_databait_2(df, label_column, labels_rand[0], labels_rand[1], config['time_column'])
                dbsent = sent.create_setence_2(stats, config['entry_phrase'], config['column_phrase'])
                columns = [label_column]
                candidate_values = {label_column:labels_rand}
                databaits.append({"labels":labels_rand,"columns":columns,"sentence":dbsent,"candidate_values":candidate_values})
    except Exception as e:
        print(e)
    finally:
        return check_databait(databaits)

def generate_databait3(config=config,df=get_csv_file(config['csv_location'])):
    # Type 3
    databaits = []
    combos = []
    if len(config['fields']) >= 2:
        i = 1
        for column1, labels1 in config['fields'].items():
            fields_other = config['fields'].copy()
            fields_other.pop(column1, None)
            for label1 in labels1:
                for column2, labels2 in fields_other.items():
                    for label2 in labels2:
                        col_lab1 = column1 + str(label1)
                        col_lab2 = column2 + str(label2)
                        combo1 = [col_lab1,col_lab2]
                        combo2 = [col_lab2,col_lab1]
                        if combo1 not in combos and combo2 not in combos:
                            try:
                                stats = calc.generate_databait_3(df, column1, label1, column2, label2, config['time_column'])
                                dbsent = sent.create_sentence_3(stats, config['entry_phrase'], config['pronoun'], config['column_phrase'])
                                labels = [label1,label2]
                                columns = [column1,column2]
                                candidate_values = {column1:[label1],column2:[label2]}
                                databaits.append({"labels":labels,"columns":columns,"sentence":dbsent,"candidate_values":candidate_values})
                                combos.append(combo1)
                            except Exception as e:
                                exc_type, exc_obj, exc_tb = sys.exc_info()
                                fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
                                printError(e,exc_type, fname, exc_tb.tb_lineno)
    return check_databait(databaits)

def getRandomCommonVal(df,column,sample_size):
    return random.choice(df[column].value_counts()[:sample_size].index.tolist())

def generate_databait4(config=config,df=get_csv_file(config['csv_location'])):
    # Type 4
    # only works with very common values
    databaits = [] 
    fields = config['fields']
    fields.pop(config['time_column'], None)

    """ 
    # sw TODO in the future we can select the two cols
    # with the most common values
    col_counts = {}
    for column in fields.keys():
        col_counts[column] = df.nunique()[column]
    col_counts_sorted = dict(sorted(col_counts.items(), key=lambda item: item[1]))
    print(col_counts_sorted)
    exit()
    """
    
    if len(fields) >= 2:
        # sw: TODO this databait is harder to get consistent values from
        # pick columns with less a smaller number of unique values
        lookup1 = random.randint(0,1)
        lookup2 = 1
        if lookup1 == 1 : lookup2 = 0
        column1, labels1 = list(fields.items())[lookup1] # university for cs profs
        column2, labels2 = list(fields.items())[lookup2] # subfield for cs profs
        if len(labels2) >= 2:
            try:
                n = 10 # get top 10 most frequent names
                common_label = getRandomCommonVal(df,column1,10)
                stats = calc.generate_databait_4(
                    df, column1, common_label, column2, labels2[0], labels2[1], config['time_column']
                )
                dbsent = sent.create_sentence_4(stats, config['entry_phrase'], config['pronoun'], config['column_phrase'])
                labels = [common_label,labels2[0],labels2[1]]
                columns = [column1,column2]
                candidate_values = {column1:common_label, column2: [labels2[0],labels2[1]]}
                databaits.append({"labels":labels,"columns":columns,"sentence":dbsent,"candidate_values":candidate_values})
            except Exception as e:
                exc_type, exc_obj, exc_tb = sys.exc_info()
                fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
                printError(e,exc_type, fname, exc_tb.tb_lineno)  
    return check_databait(databaits)

def generate_databait5(config=config,df=get_csv_file(config['csv_location'])):
    # Type 5
    try:
        databaits = []
        label_columns = list(config['fields'].keys())
        random.shuffle(label_columns)
        for label_column in label_columns:
            labels = config['fields'][label_column]
            stats = calc.generate_databait_5(df, label_column, config['time_column'], labels)
            dbsent = sent.create_sentence_5(stats, config['entry_phrase'], config['column_phrase'])
            labels = [stats['max_label']]
            columns = [label_column]
            candidate_values = {label_column:labels}
            databaits.append({"labels":labels,"columns":columns,"sentence":dbsent,"candidate_values":candidate_values})
    except Exception as e:
        exc_type, exc_obj, exc_tb = sys.exc_info()
        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        printError(e,exc_type, fname, exc_tb.tb_lineno)
    finally:
        return check_databait(databaits)


def generate_databait6(config=config,df=get_csv_file(config['csv_location'])):
    # Type 6
    try:
        databaits = []
        label_columns = list(config['fields'].keys())
        random.shuffle(label_columns)
        for label_column in label_columns:
            labels = config['fields'][label_column]
            stats = calc.generate_databait_6(df, label_column, config['time_column'], labels)
            dbsent = sent.create_sentence_6(stats, config['entry_phrase'], config['column_phrase'])
            labels = [stats['max_label']]
            columns = [label_column]
            candidate_values = {label_column:labels}
            databaits.append({"labels":labels,"columns":columns,"sentence":dbsent,"candidate_values":candidate_values})
    except Exception as e:
        exc_type, exc_obj, exc_tb = sys.exc_info()
        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        printError(e,exc_type, fname, exc_tb.tb_lineno)
    finally:
        return check_databait(databaits)

def generate_databait7(config=config,df=get_csv_file(config['csv_location'])):
    # Type 7
    try:
        databaits = []
        for label_column,values in config['fields'].items():
            for field_value in values:
                historical_event, historical_event_year = get_historical_event()
                stats = calc.generate_databait_7(df, label_column, field_value, config['time_column'], historical_event, historical_event_year)
                dbsent = sent.create_sentence_7(stats, config['entry_phrase'], config['pronoun'], config['column_phrase'])
                year_value = clean_year(stats['year'])
                labels = [field_value, year_value]
                columns = [label_column,config['time_column']]
                candidate_values = {label_column:[field_value],config['time_column']:[year_value]}
                databaits.append({"labels":labels,"columns":columns,"sentence":dbsent,"candidate_values":candidate_values})
    except Exception as e:
        exc_type, exc_obj, exc_tb = sys.exc_info()
        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        printError(e,exc_type, fname, exc_tb.tb_lineno)
    finally:
        return check_databait(databaits)

def generate_databait8(config=config,df=get_csv_file(config['csv_location'])):
    # Type 8 - Only if columns share values <-- have to test source data for this (it's okay to gracefull fail)
    try:
        databaits = []
        selected_column = config['selected_column']
        if len(config['fields']) >= 2:
            time_col = config['time_column']
            label_columns = list(config['fields'].keys())
            if time_col in label_columns: label_columns.remove(time_col)
            random.shuffle(label_columns)
            for label_column in label_columns:
            #for label_column in config['fields'].keys():
                label_column_descriptor = get_column_descriptor(label_column)
                selected_column_descriptor = get_column_descriptor(selected_column)
                if label_column_descriptor is not False and selected_column_descriptor is not False and label_column_descriptor == selected_column_descriptor and label_column != selected_column:
                    stats = calc.generate_databait_8(df, selected_column, label_column) # TODO: partially hardcoded for csprofs for now
                    dbsent = sent.create_sentence_8(stats, config['entry_phrase'], config['column_phrase'], selected_column_descriptor)
                    labels=[] # only column names
                    columns = [selected_column, label_column]
                    candidate_values = {}
                    databaits.append({"labels":labels,"columns":columns,"sentence":dbsent,"candidate_values":candidate_values})
    except Exception as e:
        exc_type, exc_obj, exc_tb = sys.exc_info()
        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        printError(e,exc_type, fname, exc_tb.tb_lineno)
    finally:
        return check_databait(databaits)

def generate_databait9(config,df=get_csv_file(config['csv_location'])):
    # Type 9
    try:
        databaits = []
        time_col = config['time_column']
        for label_column, labels in config['fields'].items():
            if label_column != time_col:
                stats = calc.generate_databait_9(df, label_column, time_col, labels)
                dbsent = sent.create_sentence_9(stats, config['entry_phrase'], config['column_phrase'])
                oldest_year = clean_year(stats['oldest_year'])
                latest_year = clean_year(stats['latest_year'])
                labels = [stats['label'], oldest_year, latest_year] 
                columns = [label_column, time_col]
                candidate_values = {label_column:[stats['label']],time_col:[oldest_year,latest_year]}
                databaits.append({"labels":labels,"columns":columns,"sentence":dbsent,"candidate_values":candidate_values})
    except Exception as e:
        exc_type, exc_obj, exc_tb = sys.exc_info()
        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        printError(e,exc_type, fname, exc_tb.tb_lineno)
    finally:
        return check_databait(databaits)


def generate_databait10(config=config,df=get_csv_file(config['csv_location'])):
    # Type 10     
    try:
        databaits = []
        time_col = config['time_column']
        label_columns = list(config['fields'].keys())
        if time_col in label_columns: label_columns.remove(time_col)
        random.shuffle(label_columns)
        for label_column in label_columns:
            labels = config['fields'][label_column]
            stats = calc.generate_databait_10(df, label_column, time_col, labels)
            dbsent = sent.create_sentence_10(stats, config['entry_phrase'], config['column_phrase'])
            labels_up_down = stats['up_labels'] + stats['down_labels']
            oldest_year = clean_year(stats['oldest_year'])
            latest_year = clean_year(stats['latest_year'])
            years = [oldest_year, latest_year]
            labels = labels_up_down + years
            columns = [label_column, time_col]
            candidate_values = {label_column:labels_up_down, time_col:years}
            databaits.append({"labels":labels,"columns":columns,"sentence":dbsent,"candidate_values":candidate_values})
    except Exception as e:
        exc_type, exc_obj, exc_tb = sys.exc_info()
        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        printError(e,exc_type, fname, exc_tb.tb_lineno)
    finally:
        return check_databait(databaits)

def update_databaits_defaults(args):
    for arg in vars(args):
        val = getattr(args, arg)
        if arg in config and val is not empty:
            config[arg] = val

def system_generated_random_databait(printDatabait = False, tweet = False):
    idSession = 2            # system user session
    idInteractionType = 36   # databait-create-system-random
    idDatabaitCreateType = 9 # system-random
    databaits = get_random_databait(idSession, idInteractionType, idDatabaitCreateType)
    if printDatabait:
        print(databaits)
    if tweet and databaits:
        print('going to tweet! :)')
        twitter_url = twt.post_tweet(databaits[0]['sentence'], databaits[0]['labels'], config['twitter'], databaits[0]['idDatabait'])
        db.insert_new_tweet(config['database'],idSession,idInteractionType,databaits[0]['idDatabait'],twitter_url) 

if __name__ == '__main__':
    # python3 generate_databaits.py --csv "./professors.csv" 
    parser = argparse.ArgumentParser(description='Create DataBaits from a CSV')
    parser.add_argument('--csv', required=True,
                        help='Either a URL or location on your filesystem for a CSV file to analyze.')
    parser.add_argument('--entry_phrase', default='', 
                        help='A Noun to describe the dataset. ')
    parser.add_argument('--pronoun', default='',
                        help='A pronoun to use within the sentence templates.')
    parser.add_argument('--column_phrase', default='',
                        help='Specific phrases used per column to use within the sentence templates.')
    parser.add_argument('--time_column', default='',
                        help='The number of years from present day backwards to analyze time series data.')
    parser.add_argument('--time_range', default='',
                        help='The number of times (i.e., years) from present day backwards to analyze time series data.')
    parser.add_argument('--fields', default='',
                        help='The column names and values to generate a DataBait')
    parser.add_argument('--debug', default=False,
                        help='Export errors and debug statements to a txt file')
    feature_parser = parser.add_mutually_exclusive_group(required=False)
    feature_parser.add_argument('--tweet', dest='tweet', action='store_true')
    feature_parser.add_argument('--no-tweet', dest='tweet', action='store_false')
    parser.set_defaults(tweet=False)
    
    args = parser.parse_args()

    debug = bool(args.debug)
    tweet = bool(args.tweet)
    
    config['csv_location'] = args.csv
    system_generated_random_databait(printDatabait = True, tweet = tweet)

    """
    # similar databait
    value = 'Arizona State University'
    rowValues = {
                    'University':['Arizona State University'],
                    'SubField':['Computer Security'],
                    'JoinYear':['1994'],
                    'Bachelors':['University of California, Santa Barbara'],
                    'Doctorate':['University of California, Santa Barbara'],
                }
    #rowValues = {'University':'Arizona State University','SubField':'Computer Security','JoinYear':'1994','Bachelors':'University of California, Santa Barbara','Doctorate':'University of California, Santa Barbara',}
    
    idSession =  2
    idInteractionType = 26 # databait-create-right-click
    idDatabaitCreateType = 3 # right-click
    # idSession, idInteractionType, idDatabaitCreateType, idUniqueId, value, rowValues, config=config,df=get_csv_file(config['csv_location'])
    databaits = get_similar_databait(idSession, idInteractionType, idDatabaitCreateType, idUniqueId = 1, value = 'Arizona State University', rowValues = rowValues)
    print(databaits)
    """
