import sys
import json
import flask
import database

SERVERERR = 'A server error occurred. Please contact the system \
    administrator.'
app = flask.Flask(__name__, template_folder='.')

@app.route('/', methods=['GET'])
@app.route('/index', methods=['GET'])
def index():
    return flask.send_file('index.html')

@app.route('/regoverviews', methods=['GET'])
def regoverviews():
    dept = flask.request.args.get('dept', '')
    coursenum = flask.request.args.get('coursenum', '')
    area = flask.request.args.get('area', '')
    title = flask.request.args.get('title', '')

    try:
        overviews = database.get_overviews(dept, coursenum, area, title)
        json_doc = json.dumps([True, overviews])
    except Exception as ex:
        print(f"{sys.argv[0]}: {ex}", file=sys.stderr)
        json_doc = json.dumps([False, SERVERERR])

    response = flask.make_response(json_doc)
    response.headers['Content-Type'] = 'application/json'
    return response

@app.route('/regdetails', methods=['GET'])
def regdetails():
    id = flask.request.args.get('classid')
    if id is None or id == '':
        json_doc = json.dumps([False, "missing classid"])
        response = flask.make_response(json_doc)
        response.headers['Content-Type'] = 'application/json'
        return response

    try:
        classid = int(id)
    except Exception:
        json_doc = json.dumps([False, "non-integer classid"])
        response = flask.make_response(json_doc)
        response.headers['Content-Type'] = 'application/json'
        return response

    try:
        details = database.get_details(classid)
        json_doc = json.dumps([True, details])
    except ValueError:
        json_doc = json.dumps([False,
                            f"no class with classid {classid} exists"])
    except Exception as ex:
        print(f"{sys.argv[0]}: {ex}", file=sys.stderr)
        json_doc = json.dumps([False, SERVERERR])

    response = flask.make_response(json_doc)
    response.headers['Content-Type'] = 'application/json'
    return response
