"""
QA and Testing Blueprint Initialization
"""
from flask import Blueprint

qa_bp = Blueprint('qa', __name__)

from app.blueprints.qa import routes

