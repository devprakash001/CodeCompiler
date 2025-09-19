# Online Code Compiler

A Django-based online code compiler that supports HTML, CSS, JavaScript, Python, and Java. The system provides a secure environment for code execution using Docker containers and includes features like real-time preview, syntax highlighting, and code management.

## Features

- Support for multiple programming languages:
  - HTML/CSS/JavaScript with real-time preview
  - Python execution in secure Docker containers
  - Java execution in secure Docker containers
- User authentication and authorization
- Code editor with syntax highlighting
- Save and manage code submissions
- View execution history and results
- Admin dashboard for monitoring and management

## Prerequisites

- Python 3.9 or higher
- Docker
- pip (Python package manager)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd online-code-compiler
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Build the Docker image:
```bash
docker build -t code_compiler_exec .
```

5. Run database migrations:
```bash
python manage.py migrate
```

6. Create a superuser (admin):
```bash
python manage.py createsuperuser
```

## Running the Application

1. Start the Django development server:
```bash
python manage.py runserver
```

2. Access the application at `http://localhost:8000`

## Security Features

- Code execution in isolated Docker containers
- Resource limits on containers (memory, CPU)
- Network isolation for code execution
- Timeout limits for code execution
- User authentication and authorization
- Admin monitoring capabilities

## Usage

1. Register a new account or log in
2. Create a new code submission or edit an existing one
3. Write your code in the editor
4. For HTML/CSS/JS:
   - Use the preview pane to see real-time results
5. For Python/Java:
   - Click "Run" to execute the code
   - View the output in the output pane
6. Save your code for future reference
7. View your submission history and execution results

## Admin Features

- Monitor all code executions
- Manage users and their permissions
- View execution statistics
- Monitor for potential security threats

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details. 