from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.todo import Todo, db

web = Blueprint('web', __name__)

@web.route('/')
def index():
    todos = Todo.query.order_by(Todo.created_at.desc()).all()
    stats = {
        'total': Todo.query.count(),
        'completed': Todo.query.filter_by(completed=True).count(),
        'active': Todo.query.filter_by(completed=False).count()
    }
    return render_template('index.html', todos=todos, stats=stats)

@web.route('/add', methods=['POST'])
def add_todo():
    try:
        title = request.form.get('title', '').strip()
        if not title:
            flash('Title is required', 'error')
            return redirect(url_for('web.index'))
        
        Todo.create(title=title)
        flash('Todo added successfully', 'success')
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
    
    return redirect(url_for('web.index'))

@web.route('/toggle/<int:todo_id>', methods=['POST'])
def toggle_todo(todo_id):
    try:
        todo = Todo.query.get_or_404(todo_id)
        todo.update(completed=not todo.completed)
        flash('Todo updated successfully', 'success')
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
    
    return redirect(url_for('web.index'))

@web.route('/edit/<int:todo_id>', methods=['POST'])
def edit_todo(todo_id):
    try:
        todo = Todo.query.get_or_404(todo_id)
        title = request.form.get('title', '').strip()
        
        if not title:
            flash('Title is required', 'error')
            return redirect(url_for('web.index'))
        
        todo.update(title=title)
        flash('Todo updated successfully', 'success')
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
    
    return redirect(url_for('web.index'))

@web.route('/delete/<int:todo_id>', methods=['POST'])
def delete_todo(todo_id):
    try:
        todo = Todo.query.get_or_404(todo_id)
        todo.delete()
        flash('Todo deleted successfully', 'success')
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
    
    return redirect(url_for('web.index'))