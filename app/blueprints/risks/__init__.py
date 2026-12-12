"""
Risk Management Blueprint Initialization
"""
from flask import Blueprint

risks_bp = Blueprint('risks', __name__)

from app.blueprints.risks import routes

