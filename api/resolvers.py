from datetime import date

from .models import Post, db


def create_post_resolver(obj, info, title, description):
    try:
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
            "post": post.to_dict(),
            "posts": [post.to_dict()],
        }
    except ValueError:
        payload = {
            "success": False,
            "errors": ["Incorrect date format provided. Date should be in the format dd-mm-yyyy"],
            "post": None,
            "posts": [],
        }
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
            "post": post.to_dict() if post else None,
            "posts": [post.to_dict()] if post else [],
        }
    except AttributeError:
        payload = {
            "success": False,
            "errors": [f"item matching id {id} not found"],
            "post": None,
            "posts": [],
        }
    return payload


def getPost_resolver(obj, info, id):
    try:
        post = Post.query.get(id)
        payload = {
            "success": True,
            "post": post.to_dict(),
            "posts": [post.to_dict()],
        }
    except AttributeError:
        payload = {
            "success": False,
            "errors": [f"Post item matching {id} not found"],
            "post": None,
            "posts": [],
        }
    return payload


def listPosts_resolver(obj, info):
    try:
        posts = [post.to_dict() for post in Post.query.all()]
        payload = {
            "success": True,
            "posts": posts,
        }
    except Exception as error:
        payload = {
            "success": False,
            "errors": [str(error)],
        }
    return payload


def delete_post_resolver(obj, info, id):
    try:
        post = Post.query.get(id)
        if post:
            db.session.delete(post)
            db.session.commit()
            payload = {
                "success": True,
                "post": None,
                "posts": [],
            }
        else:
            payload = {
                "success": False,
                "errors": [f"Post item matching {id} not found"],
                "post": None,
                "posts": [],
            }
    except Exception as error:
        payload = {
            "success": False,
            "errors": [str(error)],
            "post": None,
            "posts": [],
        }
    return payload
