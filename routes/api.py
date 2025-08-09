from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.todo import Todo, db
from models.user import User

api = Blueprint('api', __name__)

@api.route('/todos', methods=['GET'])
@jwt_required()
def get_todos():
    try:
        user_id = get_jwt_identity()
        todos = Todo.query.filter_by(user_id=user_id).order_by(Todo.created_at.desc()).all()
        return jsonify([todo.to_dict() for todo in todos]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/todos', methods=['POST'])
@jwt_required()
def create_todo():
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or not data.get('title'):
            return jsonify({'error': 'Title is required'}), 400
        
        title = data['title'].strip()
        completed = data.get('completed', False)
        
        if not title:
            return jsonify({'error': 'Title cannot be empty'}), 400
        
        todo = Todo.create(title=title, user_id=user_id, completed=completed)
        return jsonify(todo.to_dict()), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/todos/<int:todo_id>', methods=['GET'])
@jwt_required()
def get_todo(todo_id):
    try:
        user_id = get_jwt_identity()
        todo = Todo.query.filter_by(id=todo_id, user_id=user_id).first_or_404()
        return jsonify(todo.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 404

@api.route('/todos/<int:todo_id>', methods=['PUT'])
@jwt_required()
def update_todo(todo_id):
    try:
        user_id = get_jwt_identity()
        todo = Todo.query.filter_by(id=todo_id, user_id=user_id).first_or_404()
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        update_data = {}
        if 'title' in data:
            title = data['title'].strip()
            if not title:
                return jsonify({'error': 'Title cannot be empty'}), 400
            update_data['title'] = title
        
        if 'completed' in data:
            update_data['completed'] = bool(data['completed'])
        
        if update_data:
            todo = todo.update(**update_data)
        
        return jsonify(todo.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/todos/<int:todo_id>', methods=['DELETE'])
@jwt_required()
def delete_todo(todo_id):
    try:
        user_id = get_jwt_identity()
        todo = Todo.query.filter_by(id=todo_id, user_id=user_id).first_or_404()
        todo.delete()
        return jsonify({'message': 'Todo deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/todos/stats', methods=['GET'])
@jwt_required()
def get_stats():
    try:
        user_id = get_jwt_identity()
        total = Todo.query.filter_by(user_id=user_id).count()
        completed = Todo.query.filter_by(user_id=user_id, completed=True).count()
        active = total - completed
        
        return jsonify({
            'total': total,
            'completed': completed,
            'active': active,
            'completion_rate': round((completed / total * 100) if total > 0 else 0, 2)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500