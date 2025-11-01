import json
from itertools import count

from bson import ObjectId, json_util
from dns.e164 import query
from flask import Flask, render_template, redirect, request, session, jsonify
from bson import ObjectId

from datetime import datetime
import pymongo
import os


APP_ROOT = os.path.dirname(os.path.abspath(__file__))
PROFILES_PATH = APP_ROOT + "/static/photos"
FILES_PATH = APP_ROOT + "/static/files"
my_client = pymongo.MongoClient("mongodb://localhost:27017")
my_database = my_client["task_management"]
admin_collections = my_database["admin"]
project_manager_collections = my_database["project_manager"]
projects_collections = my_database["projects"]
sub_tasks_collections = my_database["sub_tasks"]
tasks_collections = my_database["tasks"]
team_member_collections = my_database["team_member"]


app = Flask(__name__)
app.secret_key = "task_management"

admin_username = "admin"
admin_password = "admin"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/admin")
def admin_login():
    return render_template("admin_login.html")


@app.route("/admin_login_action", methods=['post'])
def admin_login_action():
    username = request.form.get("username")
    password = request.form.get("password")
    if admin_username == admin_username and admin_password == admin_password:
        session['role'] = 'admin'
        return render_template("admin_home.html")
    else:
        return render_template("message.html", message="invalid login details")


@app.route("/admin_home")
def admin_home():
    team_member_count = team_member_collections.count_documents({})
    project_manager_count  =project_manager_collections.count_documents({})
    tasks_count =  tasks_collections.count_documents({})
    return render_template("admin_home.html",tasks_count=tasks_count,project_manager_count=project_manager_count,team_member_count=team_member_count)


@app.route("/project_manager_registration")
def project_manager_registration():
    return render_template("project_manager_registration.html")


@app.route("/project_manager")
def project_manager():
    return render_template("project_manager_login.html")


@app.route("/project_manager_registration_action", methods=['post'])
def project_manager_registration_action():
    first_name = request.form.get("first_name")
    last_name = request.form.get("last_name")
    email = request.form.get("email")
    phone = request.form.get("phone")
    address = request.form.get("address")
    password = request.form.get("password")
    state = request.form.get("state")
    city = request.form.get("city")
    zip = request.form.get("zip")

    query = {"email": email}
    count = project_manager_collections.count_documents(query)

    if count > 0:
        return render_template("message.html", message="Duplicate Email Address")

    query = {"phone": phone}
    count = project_manager_collections.count_documents(query)
    if count > 0:
        return render_template("message.html", message="Duplicate phone Number")

    query = {"first_name": first_name,"last_name":last_name, "email": email, "phone": phone, "address": address, "password": password,
             "state": state,"city":city,"zip_code":zip,"status": 'unauthorised'}
    project_manager_collections.insert_one(query)
    return render_template("message1.html", message="Project Manager Registration Successful")

@app.route("/project_manager_login_action", methods=['post'])
def project_manager_login_action():
    email = request.form.get("email")
    password = request.form.get("password")
    query = {"email": email, "password": password}
    count = project_manager_collections.count_documents(query)
    if count > 0:
        project_manager = project_manager_collections.find_one(query)
        if project_manager['status'] == 'authorised':
            session['project_manager_id'] = str(project_manager['_id'])
            session['user_id'] = str(project_manager['_id'])
            session['role'] = 'PROJECT MANAGER'
            return redirect("/project_manager_home")
        else:
            return render_template("message1.html",message="you are not authorized ")
    else:
        return render_template("message1.html", message="Invalid login details")


@app.route("/project_manager_home")
def project_manager_home():
    return render_template("project_manager_home.html")


@app.route("/view_project_manager")
def view_project_manager():
    query = {}
    project_managers = project_manager_collections.find(query)
    project_managers = list(project_managers)
    print(project_managers)
    return render_template("view_project_manager.html", project_managers=project_managers)

@app.route("/authorise_project_manager")
def authorise_project_manager():
    project_manager_id = request.args.get('project_manager_id')
    query = {"_id": ObjectId(project_manager_id)}
    query2 = {"$set": {"status": "authorised"}}
    project_manager_collections.update_one(query, query2)
    return redirect("/view_project_manager")

@app.route("/unauthorise_project_manager")
def unauthorise_project_manager():
    project_manager_id = request.args.get('project_manager_id')
    if not project_manager_id:
        return render_template("message.html", message="Invalid Project Manager ID")
    try:
        query = {"_id": ObjectId(project_manager_id)}
        query2 = {"$set": {"status": "unauthorised"}}
        project_manager_collections.update_one(query, query2)
        return redirect("/view_project_manager")
    except:
        return render_template("message.html", message="Invalid Project Manager ID")

@app.route("/team_member")
def team_member():
    return render_template("team_member_login.html")

@app.route("/team_member_login_action", methods=['post'])
def team_member_login_action():
    email = request.form.get("email")
    password = request.form.get("password")

    query = {"email": email, "password": password}
    count = team_member_collections.count_documents(query)
    if count > 0:
        team_member = team_member_collections.find_one(query)
        if team_member['status'] == 'authorized':
            session['team_member_id'] = str(team_member['_id'])
            session['user_id'] = str(team_member['_id'])
            session['role'] = 'Team Member'
            return redirect("/team_member_home")
        else:
            return render_template("message2.html",message="you are not authorized ")
    else:
        return render_template("message2.html", message="Invalid login details")

@app.route("/team_member_registration_action", methods=['post'])
def team_member_registration_action():
    first_name = request.form.get("first_name")
    last_name = request.form.get("last_name")
    email = request.form.get("email")
    phone = request.form.get("phone")
    address = request.form.get("address")
    password = request.form.get("password")
    state = request.form.get("state")
    city = request.form.get("city")
    zip = request.form.get("zip")

    query = {"email": email}
    count = team_member_collections.count_documents(query)

    if count > 0:
        return render_template("message.html", message="Duplicate Email Address")

    query = {"phone": phone}
    count = team_member_collections.count_documents(query)
    if count > 0:
        return render_template("message.html", message="Duplicate phone Number")

    query = {"first_name": first_name,"last_name":last_name, "email": email, "phone": phone, "address": address, "password": password,
             "state": state,"city":city,"zip_code":zip,"status": 'unauthorised'}
    team_member_collections.insert_one(query)
    return render_template("message2.html", message="Team Member Registration Successful")

@app.route("/team_member_registration")
def team_member_registration():
    return render_template("team_member_registration.html")

@app.route("/team_member_home")
def team_member_home():
    return render_template("/team_member_home.html")

@app.route("/view_team_members")
def view_team_members():
    query = {}
    team_members = team_member_collections.find(query)
    team_members = list(team_members)
    print(team_members)
    return render_template("view_team_member.html", team_members=team_members)

@app.route("/authorize_team_member")
def authorize_team_member():
    team_member_id = request.args.get('team_member_id')
    if not team_member_id:
        return render_template("message.html", message="Invalid Member ID")
    try:
        query = {"_id": ObjectId(team_member_id)}
        query2 = {"$set": {"status": "authorized"}}
        team_member_collections.update_one(query, query2)
        return redirect("/view_team_members")
    except:
        return render_template("message.html", message="Invalid Member ID")

@app.route("/unauthorize_team_member")
def unauthorize_team_member():
    team_member_id = request.args.get('team_member_id')
    if not team_member_id:
        return render_template("message.html", message="Invalid Member ID")
    try:
        query = {"_id": ObjectId(team_member_id)}
        query2 = {"$set": {"status": "unauthorized"}}
        team_member_collections.update_one(query, query2)
        return redirect("/view_team_members")
    except:
        return render_template("message.html", message="Invalid Member ID")

@app.route("/projects")
def projects():
        sender_id = None
        if session.get("role") == "Team Member":
            team_member_id = ObjectId(session["team_member_id"])
            sender_id = team_member_id
            query = {
                "team_members": {
                    "$elemMatch": {
                        "team_member_id": team_member_id,
                        "status": "joined"
                    }
                }
            }
        elif session['role']=='admin':
            query={}
        else:
            query = {}
            sender_id = session['project_manager_id']
        projects = list(projects_collections.find(query))

        return render_template("projects.html",str=str,projects=projects,get_project_manager_name_by_project_manager_id=get_project_manager_name_by_project_manager_id,get_team_members_by_team_member_id=get_team_members_by_team_member_id,team_member=team_member,get_user_details_by_id=get_user_details_by_id,sender_id=sender_id)

@app.route("/join_project")
def join_project():
    query = {}
    projects = projects_collections.find(query)

    return render_template("join_project.html",projects=projects,get_project_manager_name_by_project_manager_id=get_project_manager_name_by_project_manager_id,get_team_members_by_team_member_id=get_team_members_by_team_member_id,team_member=team_member,get_is_grow_joined=get_is_grow_joined)

@app.route("/join")
def join():
    project_id = request.args.get("project_id")
    print(project_id)
    team_members = {
        "team_member_id": ObjectId(session['team_member_id']),
        "joined_date": datetime.now(),
        "status": "joined"
    }
    projects_collections.update_one(
        {"_id": ObjectId(project_id)},
        {"$push": {"team_members": team_members}}
    )
    return render_template("message.html",message='Joined Successfull')



@app.route("/add_project")
def add_project():
    project_manager_id = request.args.get("project_manager_id")
    query = {"project_manager_id": ObjectId(project_manager_id)}
    project_managers=project_manager_collections.find(query)
    project_managers=list(project_managers)
    query = {"status": "authorized"}
    team_members = team_member_collections.find(query)
    team_members = list(team_members)
    query ={}
    projects = projects_collections.find(query)


    return render_template("add_project.html", team_members=team_members,project_managers=project_managers,projects=projects,get_project_manager_name_by_project_manager_id=get_project_manager_name_by_project_manager_id)


@app.route("/add_project_action", methods=['POST'])
def add_project_action():
    team_member_id = request.form.getlist("team_member_id")
    project_title= request.form.get("project_title")
    description = request.form.get("description")
    created_date_time = datetime.now()
    project_manager_id =  ObjectId(session.get('user_id'))
    picture  = request.files.get("picture")
    team_member_ids = request.form.getlist("team_member_id")

    path = PROFILES_PATH + "/" + picture.filename
    picture.save(path)

    query = {"project_title": project_title, "description": description, "created_date_time": created_date_time,"picture":picture.filename,  "project_manager_id":session['project_manager_id']}
    result = projects_collections.insert_one(query)
    project_id = result.inserted_id
    team_members = {
        "team_member_id": ObjectId(session['project_manager_id']),
        "joined_date": datetime.now(),
        "status": "joined"
    }
    projects_collections.update_one(
        {"_id": ObjectId(project_id)},
        {"$push": {"team_members": team_members}}
    )
    return redirect('/projects')

def get_project_manager_name_by_project_manager_id(project_manager_id):
    print(project_manager_id)
    query={'_id':project_manager_id}
    project_managers=project_manager_collections.find_one(query)
    print(project_managers)
    return project_managers

def get_is_grow_joined(project_id):
    team_member_id = session['team_member_id']
    print(team_member_id)
    query = {"_id":ObjectId(project_id),"team_members.team_member_id":ObjectId(team_member_id)}
    count = projects_collections.count_documents(query)
    print(count)
    return count


def get_team_members_by_team_member_id(team_member_id):
    print(team_member_id)
    query={'_id':team_member_id}
    team_members=team_member_collections.find_one(query)

    return team_members





project_manager_collections.find_one({'_id': ObjectId("67ff8a556eed1f92e065735d")})





def get_user_details_by_id(user_id):
    query = {'_id': ObjectId(user_id)}
    user = team_member_collections.find_one(query)
    if user:
        print("Team member result:", user)
        return {
            "name": f"{user.get('first_name', 'Unknown')} {user.get('last_name', '')}",
            "email": user.get("email", "Not available"),
            "phone": user.get("phone", "Not available")
        }

    user = project_manager_collections.find_one(query)
    if user:
        print("Project manager result:", user)
        return {
            "name": f"{user.get('first_name', 'Unknown')} {user.get('last_name', '')}",
            "email": user.get("email", "Not available"),
            "phone": user.get("phone", "Not available")
        }

    return {
        "name": "Unknown",
        "email": "Not available",
        "phone": "Not available"
    }

@app.route("/task")
def task():
    project_id = request.args.get("project_id")

    project_manager_id = request.args.get("project_manager_id")
    assigned_by_member_id = request.args.get("assigned_by_member_id")
    assigned_to_member_id = request.args.get("assigned_to_member_id")

    if session.get("role") == "Team Member":
        team_member_id = ObjectId(session['team_member_id'])
        query = {"project_id": ObjectId(project_id)}
    elif session['role']=='admin':
        query = {"project_id": ObjectId(project_id)}
    else:
        query = {"project_id":ObjectId(project_id)}

    tasks = list(tasks_collections.find(query))
    team_query = {"status": "authorized"}
    team_members = team_member_collections.find(team_query)
    team_members = list(team_members)


    tasks = list(tasks_collections.find(query))
    print(tasks)
    for task in tasks:
        task['_id'] = str(task['_id'])
        task['assigned_to_member_id'] = str(task['assigned_to_member_id'])

        task_discussions = task.get('task_discussions', [])
        for discussion in task_discussions:
            message_by_id = discussion.get("message_by")
            if message_by_id:
                user = get_user_details_by_id(str(message_by_id))
                if user:
                    discussion['message_by_name'] = user.get('name', 'Unknown')

    return render_template("task.html", team_members=team_members,tasks=tasks,project_id=project_id,project_manager_id=project_manager_id,get_user_details_by_id=get_user_details_by_id,assigned_by_member_id=assigned_by_member_id,get_project_manager_name_by_project_manager_id=get_project_manager_name_by_project_manager_id,assigned_to_member_id=assigned_to_member_id,str=str)

@app.route("/add_task_action", methods=["POST"])
def add_task_action():
    project_id = request.form.get("project_id")
    task_title = request.form.get("task_title")
    description = request.form.get("description")
    assigned_date = datetime.now()
    expected_completed_date = request.form.get("expected_completed_date")
    assigned_to_member_id = (request.form.get("assigned_to_member_id"))
    assigned_by_member_id = (session.get('user_id'))
    assigned_by_member = (session.get('role'))
    print("Session user ID (assigned_by_member_id):", session.get('user_id'))
    status = request.form.get('status')
    files = request.files.getlist("files")
    assigned_by_role = request.form.get('assigned_by_role')

    files2  =[]
    for file in files:
        path = FILES_PATH+"/"+file.filename
        file.save(path)
        files2.append(file.filename)
    query = {"task_title": task_title,"assigned_by_role":assigned_by_role,"assigned_by_member":assigned_by_member,"project_id":ObjectId(project_id),"expected_completed_date":expected_completed_date,"status":'Assigned',"description": description, "assigned_to_member_id": ObjectId(assigned_to_member_id),  "assigned_by_member_id": ObjectId(assigned_by_member_id) ,"assigned_date":assigned_date}
    result = tasks_collections.insert_one(query)
    task_id = result.inserted_id

    tasks_collections.update_one(
        {"_id": ObjectId(task_id)},
        {"$push": {"task_resources": {"$each": files2}}}
    )

    return redirect("/task?project_id="+str(project_id)+"&task_id="+str(task_id))

@app.route("/add_comment_action",methods=['post'])
def add_comment_action():
    task_id = request.form.get("task_id")
    bug_comment = request.form.get("bug_comment")
    discussion = request.form.get("discussion")
    message_by = None
    if session['role']=='Team Member':
        message_by = session['user_id']
    elif session['role']=='PROJECT MANAGER':
        message_by = session['project_manager_id']
    task_discussions = {
        "task_id": ObjectId(task_id),
        "message_by": ObjectId(message_by),
        "date": datetime.now(),
        "bug_comment": bug_comment,
        "discussion": discussion
    }
    tasks_collections.update_one(
        {"_id": ObjectId(task_id)},
        {"$push": {"task_discussions": task_discussions}}
    )
    return redirect("/discussion?task_id="+str(task_id))

@app.route("/to_do")
def to_do():
    task_id = request.args.get("task_id")
    project_id = request.args.get("project_id")
    query = {"_id": ObjectId(task_id)}
    query1 = {"$set": {"status": "To Do"}}
    tasks_collections.update_one(query, query1)
    return redirect("/task?project_id="+str(project_id))

@app.route("/complete")
def complete():
    task_id = request.args.get("task_id")
    project_id = request.args.get("project_id")
    query = {"_id": ObjectId(task_id)}
    query1 = {"$set": {"status": "Completed"}}
    tasks_collections.update_one(query, query1)
    return redirect("/task?project_id="+str(project_id))

@app.route("/sub_task")
def sub_task():
    task_id = request.args.get("task_id")
    assigned_by_member_id = request.args.get("assigned_by_member_id")
    assigned_to_member_id = request.args.get("assigned_to_member_id")
    print(assigned_by_member_id)
    query ={}
    sub_tasks = sub_tasks_collections.find(query)
    return render_template("sub_task.html",task_id=task_id,assigned_by_member_id=assigned_by_member_id,assigned_to_member_id=assigned_to_member_id,sub_tasks=sub_tasks,get_project_manager_name_by_project_manager_id=get_project_manager_name_by_project_manager_id,get_user_details_by_id=get_user_details_by_id)

@app.route("/sub_task_action",methods=['POST'])
def sub_task_action():
    assigned_date = datetime.now()
    task_id = request.form.get("task_id")
    assigned_by_member_id = request.form.get("assigned_by_member_id")
    assigned_to_member_id = request.form.get("assigned_to_member_id")
    description = request.form.get("description")
    sub_task_title = request.form.get("sub_task_title")
    query = {"sub_task_title": sub_task_title,"description":description,"assigned_date":assigned_date,"task_id":ObjectId(task_id),"assigned_by_member_id":ObjectId(assigned_by_member_id),"status":'To Do',"assigned_to_member_id":ObjectId(assigned_to_member_id)}
    sub_tasks = sub_tasks_collections.insert_one(query)
    return redirect("/sub_task?task_id="+str(task_id)+"&assigned_by_member_id="+str(assigned_by_member_id)+"&assigned_to_member_id="+str(assigned_to_member_id))

@app.route("/sub_to_do")
def sub_to_do():
    sub_task_id = request.args.get("sub_task_id")
    query = {"_id": ObjectId(sub_task_id)}
    query1 = {"$set": {"status": "Progress"}}
    sub_tasks_collections.update_one(query, query1)
    return redirect("/sub_task")

@app.route("/sub_complete")
def sub_complete():
    sub_task_id = request.args.get("sub_task_id")
    query = {"_id": ObjectId(sub_task_id)}
    query1 = {"$set": {"status": "Completed"}}
    sub_tasks_collections.update_one(query, query1)
    return redirect("/sub_task")

@app.route("/discussion")
def discussion():
    task_id = request.form.get("task_id")
    query = {}
    tasks = tasks_collections.find(query)
    tasks = list(tasks_collections.find(query))
    for task in tasks:
        task_discussions = task.get('task_discussions', [])
        for discussion in task_discussions:
            message_by_id = discussion.get("message_by")
            if message_by_id:
                user = get_user_details_by_id(str(message_by_id))
                if user:
                    discussion['message_by_name'] = user.get('name', 'Unknown')

    return render_template("discussion.html",task_id=task_id,tasks=tasks,get_user_details_by_id=get_user_details_by_id,get_project_manager_name_by_project_manager_id=get_project_manager_name_by_project_manager_id)

@app.route("/discussion_action")
def discussion_action():
    task_id = request.form.get("task_id")
    bug_comment = request.form.get("bug_comment")
    discussion = request.form.get("discussion")
    message_by = None
    if session['role'] == 'Team Member':
        message_by = session['user_id']
    elif session['role'] == 'PROJECT MANAGER':
        message_by = session['project_manager_id']
    task_discussions = {
        "task_id": ObjectId(task_id),
        "message_by": ObjectId(message_by),
        "date": datetime.now(),
        "bug_comment": bug_comment,
        "discussion": discussion
    }
    tasks_collections.update_one(
        {"_id": ObjectId(task_id)},
        {"$push": {"task_discussions": task_discussions}}
    )
    return redirect("/discussion")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")



chat_col = my_database['chats']






@app.route("/send_group_message")
def send_group_message():
    project_id = request.args.get('project_id')
    sender_id = request.args.get("sender_id")
    message = request.args.get('message')
    if session['role']=='Team Member':
        sender = team_member_collections.find_one({"_id":ObjectId(sender_id)})
        name = sender['first_name']
    elif session['role'] == 'PROJECT MANAGER':
        sender = project_manager_collections.find_one({"_id": ObjectId(sender_id)})
        name = sender['first_name']
    query = {"sender_id": ObjectId(sender_id), "project_id": ObjectId(project_id), "message": message, 'date': datetime.now().strftime('%Y-%m-%d %I:%M %p'),"name":name }
    chat_col.insert_one(query)
    return {"status": "ok"}

@app.route('/get_group_messages')
def get_group_messages():
    project_id = request.args.get('project_id')
    # Fetch messages from DB
    messages =chat_col.find({'project_id': ObjectId(project_id)})
    messages =list(messages)
    return json.loads(json_util.dumps({"messages": messages}))


@app.route("/drop")
def drop():


    project_id = request.args.get("project_id")
    team_member_id = session.get("team_member_id")
    projects_collections.update_one(
        {"_id": ObjectId(project_id)},
        {"$pull": {
            "team_members": {"team_member_id": ObjectId(team_member_id)}
        }}
    )

    return redirect("/join_project")

app.run(debug=True)
