"""
Sprint Management Blueprint Initialization
"""
from flask import Blueprint

sprints_bp = Blueprint('sprints', __name__)

from app.blueprints.sprints import routes

