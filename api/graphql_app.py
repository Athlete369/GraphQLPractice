from pathlib import Path

from flask import Flask, jsonify, request
from flask_cors import CORS
from ariadne import ObjectType, graphql_sync, load_schema_from_path, make_executable_schema
from ariadne.explorer import ExplorerGraphiQL

from .models import db
from .resolvers import (
    create_post_resolver,
    delete_post_resolver,
    getPost_resolver,
    listPosts_resolver,
    update_post_resolver,
)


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
    schema = make_executable_schema(type_defs, query, mutation, convert_names_case=True)

    @app.route("/", methods=["GET"])
    def index():
        return "My First API !!"

    @app.route("/graphql", methods=["GET"])
    def graphql_playground():
        return ExplorerGraphiQL().html(None), 200

    @app.route("/graphql", methods=["POST"])
    def graphql_server():
        data = request.get_json()
        success, result = graphql_sync(
            schema,
            data,
            context_value=request,
            debug=app.debug,
        )
        status_code = 200 if success else 400
        return jsonify(result), status_code

    return app


app = create_app()
