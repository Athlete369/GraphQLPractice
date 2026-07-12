from flask import Flask, request, jsonify
from flask_cors import CORS
from ariadne import load_schema_from_path, make_executable_schema, \
    graphql_sync, ObjectType
from ariadne.explorer import ExplorerGraphiQL
from datetime import date
from pathlib import Path

try:
    from .get_db_instance import SQLAlchemy
except ImportError:
    from get_db_instance import SQLAlchemy

db = SQLAlchemy()

def delete_post_resolver(obj, info, id):
    try:
        post = Post.query.get(id)
        db.session.delete(post)
        db.session.commit()
        payload = {"success": True, "post": post.to_dict()}
    except AttributeError:
        payload = {
            "success": False,
            "errors": ["Not found"]
        }
    return payload

def create_post_resolver(obj, info, title, description):
    try:
        print("Entering create_post_resolver", "-"*20)
        today = date.today()
        post = Post(
            title=title,
            description=description,
            created_at=today,
        )
        db.session.add(post)
        db.session.commit()
        payload = {
            "success": True,
            "post": post.to_dict()
        }
    except ValueError:  # date format errors
        payload = {
            "success": False,
            "errors": [f"Incorrect date format provided. Date should be in "
                       f"the format dd-mm-yyyy"]
        }
    print("Returning payload from create_post_resolver:", payload, "-"*20)
    return payload

def update_post_resolver(obj, info, id, title, description):
    try:
        post = Post.query.get(id)
        if post:
            post.title = title
            post.description = description
        db.session.add(post)
        db.session.commit()
        payload = {
            "success": True,
            "post": post.to_dict(),
            "posts": [post.to_dict()]
        }
    except AttributeError:  # todo not found
        payload = {
            "success": False,
            "errors": ["item matching id {id} not found"],
            "post": None,
            "posts": []
        }
    print("Returning payload from update_post_resolver:", payload, "-"*20)
    return payload

def getPost_resolver(obj, info, id):
    try:
        print("Entering getPost_resolver", "-"*20)
        post = Post.query.get(id)
        payload = {
            "success": True,
            "post": post.to_dict(),
            "posts": [post.to_dict()]
        }
    except AttributeError:  # todo not found
        payload = {
            "success": False,
            "errors": ["Post item matching {id} not found"],
            "post": None,
            "posts": []
        }
    print("Returning payload from getPost_resolver:", payload, "-"*20)
    return payload

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String)
    description = db.Column(db.String)
    created_at = db.Column(db.Date)
    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "created_at": str(self.created_at.strftime('%d-%m-%Y'))
        }

def listPosts_resolver(obj, info):
    try:
        posts = [post.to_dict() for post in Post.query.all()]
        payload = {
            "success": True,
            "posts": posts
        }
    except Exception as error:
        payload = {
            "success": False,
            "errors": [str(error)]
        }
    print("Returning payload from listPosts_resolver:", payload, "-"*20)
    return payload


def create_app(test_config=None):
    app = Flask(__name__)
    CORS(app)
    app.config.update(
        SQLALCHEMY_DATABASE_URI="sqlite:///posts.db",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    with app.app_context():
        db.create_all()
    

    query = ObjectType("Query")
    mutation = ObjectType("Mutation")
    query.set_field("listPosts", listPosts_resolver)
    query.set_field("getPost", getPost_resolver)
    mutation.set_field("createPost", create_post_resolver)
    mutation.set_field("updatePost", update_post_resolver)
    mutation.set_field("deletePost", delete_post_resolver)

    type_defs = load_schema_from_path(str(Path(__file__).with_name("schema.graphql")))
    schema = make_executable_schema(
        type_defs, query, mutation, convert_names_case=True
    )

    @app.route("/", methods=["GET"])
    def list_posts():
        # posts = Post.query.order_by(Post.id.desc()).all()
        # return jsonify({"posts": [post.to_dict() for post in posts]}), 200
        # from datetime import datetime
        # current_date = datetime.today().date()
        # new_post = Post(title="A new morning", description="A new morning details", created_at=current_date)
        # db.session.add(new_post)
        # db.session.commit()
        return 'My First API !!'
    
    @app.route("/graphql", methods=["GET"])
    def graphql_playground():
        explorer_html = ExplorerGraphiQL().html(None)
        return explorer_html, 200

    @app.route("/graphql", methods=["POST"])
    def graphql_server():
        data = request.get_json()
        success, result = graphql_sync(
            schema,
            data,
            context_value=request,
            debug=app.debug
        )
        status_code = 200 if success else 400
        return jsonify(result), status_code
    

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port= '8080',debug=True)