import generate_databaits as gendb
import json
from flask import request

from flask import Flask
app = Flask(__name__)

@app.route('/')
def hello():
    return "Hello World!"

@app.route('/api-dyk/v1/<name>')
def hello_name(name):
    return "Hello {}!".format(name)

@app.route('/api-dyk/v1/test/json')
def get_json_test():
    return "Hello Random World!"

# does not record databait in database
@app.route('/api-dyk/v1/databait/all', methods=["POST","GET"])
def get_databait_all():
    new_config = gendb.update_config_fields(request.json)
    all_databaits = gendb.get_all_databaits(new_config)
    return all_databaits

# does not record databait in database
@app.route('/api-dyk/v1/databait/<dbtype>', methods=["POST","GET"])
def get_databait_type(dbtype):
    new_config = gendb.update_config_fields(request.args.get('fields'))
    dbs = f":( Oh we are sorry something went wrong. Please try one of the following numbers in the GET request: {gendb.dbtypes}"
    if int(dbtype) in gendb.dbtypes:
        function_name = 'gendb.generate_databait'
        dbs = eval(function_name + dbtype)(new_config)
    return json.dumps(dbs)

@app.route('/api-dyk/v1/databait/random', methods=["POST"])
def get_databait_random():
    required_vars = {
            'idSession': '',
            'idInteractionType': '',
            'idDatabaitCreateType': ''
        }
    # check if request has required fields    
    for key in required_vars.keys():
        if key in request.json:
            required_vars[key] = request.json[key]
        else:
            print(f'Missing required parameter: {key}')
            return f'Missing required parameter: {key}', 400
    databait = gendb.get_random_databait(required_vars['idSession'], required_vars['idInteractionType'], required_vars['idDatabaitCreateType'])
    return json.dumps(databait)

@app.route('/api-dyk/v1/databait/similar', methods=["POST"])
def get_similar_databait():
    required_vars = {
            'idSession': '',
            'idInteractionType': '',
            'idDatabaitCreateType': '',
            'idUniqueId': '',
            'value': '',
            'rowValues': ''
        }
    # check if request has required fields    
    for key in required_vars.keys():
        if key in request.json:
            required_vars[key] = request.json[key]
        else:
            print(f'Missing required parameter: {key}')
            return f'Missing required parameter: {key}', 400
    # get a databait
    databait = gendb.get_similar_databait(required_vars['idSession'],required_vars['idInteractionType'],required_vars['idDatabaitCreateType'],required_vars['idUniqueId'],required_vars['value'],required_vars['rowValues'])
    if databait[0] == gendb.databait_fail_msg:
        # similar failed -> change required_vars['idInteractionType'] - required_vars['idDatabaitCreateType']
        databait = gendb.get_random_databait(required_vars['idSession'], required_vars['idInteractionType'], required_vars['idDatabaitCreateType'])
    return json.dumps(databait)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
