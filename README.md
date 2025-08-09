# 🚀 Flask Todo App

A simple and elegant Todo List application built with Flask, SQLAlchemy, and Bootstrap. No authentication required - just a straightforward todo management system.

## ✨ Features

- ✅ Create, Read, Update, Delete todos
- 📊 Statistics dashboard (Total/Completed/Active)
- 🎨 Beautiful Bootstrap UI with responsive design
- 💾 SQLite database for persistence
- 📱 Mobile-friendly interface
- ⚡ Real-time status updates

## 📋 System Requirements

- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

## 🛠️ Development Installation

### 1. Clone or Download Project
```bash
cd /path/to/your/project
```

### 2. Create Virtual Environment
```bash
cd flask_todo_api
python3 -m venv venv
```

### 3. Activate Virtual Environment
```bash
# macOS/Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Run Application
```bash
python app.py
```

Open your browser and go to: **http://localhost:5001**

---

## 🏭 Production Installation

### 1. Install Production Server
```bash
pip install gunicorn
```

### 2. Create Production Configuration
Create `gunicorn.conf.py`:
```python
bind = "0.0.0.0:8000"
workers = 4
worker_class = "sync"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100
timeout = 30
keepalive = 5
preload_app = True
```

### 3. Create Production App
Create `wsgi.py`:
```python
from app import create_app

application = create_app()

if __name__ == "__main__":
    application.run()
```

### 4. Run with Gunicorn
```bash
gunicorn --config gunicorn.conf.py wsgi:application
```

### 5. Nginx Configuration (Optional)
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /static {
        alias /path/to/your/app/static;
    }
}
```

---

## 🔧 Production Configuration

### 1. Update Secret Keys in `app.py`
```python
app.config['SECRET_KEY'] = 'your-production-secret-key-here'
```

### 2. Database Configuration (Optional)
```python
# For PostgreSQL
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:pass@localhost/todoapp'

# For MySQL  
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://user:pass@localhost/todoapp'
```

### 3. Disable Debug Mode
```python
app.run(debug=False, host='0.0.0.0', port=8000)
```

---

## 🎯 Usage Guide

### Main Web Interface
- **URL**: `http://localhost:5001/`
- **Features**: 
  - View all todos
  - Statistics (Total/Completed/Active)
  - Add new todos

### Todo Management
- ✅ **Add**: Enter text in input box and click "Add Todo"
- ✏️ **Edit**: Click edit button (pencil icon) and modify in popup
- ✅ **Toggle Status**: Click checkbox button to mark complete/incomplete
- 🗑️ **Delete**: Click delete button (trash icon) and confirm

### Keyboard Shortcuts
- `Enter` in add form: Add new todo
- `Enter` in edit modal: Save changes
- `Escape` in edit modal: Cancel changes

---

## 📁 Project Structure

```
flask_todo_api/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── instance/              
│   └── todos.db           # SQLite database
├── models/
│   └── todo.py            # Todo data model
├── routes/
│   └── web.py             # Web routes
├── templates/
│   └── index.html         # Main web interface
├── venv/                  # Virtual environment
└── static/                # Static files (if any)
```

---

## 🐛 Troubleshooting

### Common Issues

1. **Port Already in Use**
   ```bash
   # Change port in app.py
   app.run(debug=True, host='0.0.0.0', port=5002)
   ```

2. **Module Not Found**
   ```bash
   # Check virtual environment
   which python
   pip list
   ```

3. **Database Error**
   ```bash
   # Remove database and recreate
   rm instance/todos.db
   python app.py
   ```

4. **Permission Issues**
   ```bash
   # Fix permissions
   chmod +x app.py
   ```

### Diagnostic Commands

```bash
# Check running processes
ps aux | grep python

# Check port usage
lsof -i :5001

# View application logs
tail -f app.log
```

### Reset Application
```bash
# Complete reset
rm instance/todos.db
rm -rf __pycache__/
rm -rf models/__pycache__/
rm -rf routes/__pycache__/
python app.py
```

---

## 🔒 Security Considerations

1. **Change Secret Key** before production deployment
2. **Use HTTPS** in production
3. **Configure Firewall** appropriately
4. **Regular Database Backups**
5. **Keep Dependencies Updated**

```bash
# Check for outdated packages
pip list --outdated

# Update packages
pip install --upgrade package_name

# Update all packages
pip install --upgrade -r requirements.txt
```

---

## 📦 Dependencies

```
Flask>=3.0.0
Flask-SQLAlchemy>=3.1.1
Flask-CORS>=4.0.0
python-dateutil>=2.8.2
```

---

## 🚀 Quick Start

```bash
# Clone and setup
git clone <repository-url>
cd flask_todo_api

# Setup environment
python3 -m venv venv
source venv/bin/activate

# Install and run
pip install -r requirements.txt
python app.py
```

Open **http://localhost:5001** and start managing your todos!

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

---

## 📞 Support

If you encounter any issues or have questions:

1. Check the troubleshooting section above
2. Review the project structure
3. Create an issue in the repository
4. Contact the development team

---

## 🎉 Enjoy Your Todo Management!

Simple, fast, and efficient todo management without the complexity of user authentication. Perfect for personal use, team projects, or as a starting point for more complex applications.