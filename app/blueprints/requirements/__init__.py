"""
Requirements Blueprint Initialization
"""
from flask import Blueprint

requirements_bp = Blueprint('requirements', __name__)

from app.blueprints.requirements import routes

