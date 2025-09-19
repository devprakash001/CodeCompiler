import os
import time
import uuid
import shutil
from django.conf import settings

# Try to import Docker, but don't fail if it's not available
try:
    import docker
    DOCKER_AVAILABLE = True
    client = docker.from_env()
except Exception:
    DOCKER_AVAILABLE = False
    client = None

def prepare_code_directory(code, language):
    """Create a temporary directory and save the code to a file"""
    # Create a unique directory name
    dir_name = f"code_{uuid.uuid4().hex}"
    dir_path = os.path.join(settings.TEMP_CODE_DIR, dir_name)
    
    # Create directory if it doesn't exist
    os.makedirs(dir_path, exist_ok=True)
    
    # Write code to file based on language
    if language == 'python':
        file_path = os.path.join(dir_path, 'code.py')
        with open(file_path, 'w') as f:
            f.write(code)
    elif language == 'java':
        # Extract the class name from the Java code
        import re
        class_match = re.search(r'public\s+class\s+(\w+)', code)
        if class_match:
            class_name = class_match.group(1)
            file_path = os.path.join(dir_path, f'{class_name}.java')
        else:
            # Default to Main.java if no public class found
            file_path = os.path.join(dir_path, 'Main.java')
        with open(file_path, 'w') as f:
            f.write(code)
    
    return dir_path

def execute_code(code, language):
    """Execute code in a Docker container or locally if Docker is not available"""
    try:
        # Prepare directory with code
        code_dir = prepare_code_directory(code, language)
        
        if not DOCKER_AVAILABLE:
            # Execute code locally (for development only)
            start_time = time.time()
            output = "Docker is not available. Running in development mode.\n"
            
            if language == 'python':
                try:
                    import io
                    import sys
                    # Redirect stdout to capture output
                    old_stdout = sys.stdout
                    sys.stdout = mystdout = io.StringIO()
                    
                    with open(os.path.join(code_dir, 'code.py'), 'r') as f:
                        code_content = f.read()
                    # Execute in a new namespace to avoid conflicts
                    namespace = {}
                    exec(code_content, namespace)
                    
                    # Get the captured output
                    output += mystdout.getvalue()
                    # Restore stdout
                    sys.stdout = old_stdout
                    
                    status = 'completed'
                except Exception as e:
                    output += f"Error: {str(e)}"
                    status = 'error'
                    # Restore stdout in case of error
                    sys.stdout = old_stdout
            elif language == 'java':
                try:
                    import subprocess
                    import glob
                    # Find the Java file
                    java_files = glob.glob(os.path.join(code_dir, '*.java'))
                    if not java_files:
                        output += "No Java file found"
                        status = 'error'
                    else:
                        java_file = java_files[0]
                        class_name = os.path.splitext(os.path.basename(java_file))[0]
                        
                        # Compile Java code with optimization flags
                        compile_result = subprocess.run(
                            ['javac', '-O', '-g:none', java_file],
                            capture_output=True,
                            text=True
                        )
                        
                        if compile_result.returncode == 0:
                            # Run the compiled class with optimized JVM settings
                            run_result = subprocess.run(
                                ['java', '-server', '-Xms32m', '-Xmx256m', '-XX:+UseParallelGC', '-XX:+OptimizeStringConcat', '-XX:+UseStringDeduplication', class_name],
                                cwd=code_dir,
                                capture_output=True,
                                text=True,
                                timeout=10
                            )
                            output += run_result.stdout
                            if run_result.stderr:
                                output += "\nErrors:\n" + run_result.stderr
                            status = 'completed'
                        else:
                            output += "Compilation failed:\n" + compile_result.stderr
                            status = 'error'
                except subprocess.TimeoutExpired:
                    output += "Execution timed out"
                    status = 'timeout'
                except Exception as e:
                    output += f"Error: {str(e)}"
                    status = 'error'
            
            execution_time = time.time() - start_time
            return status, output, execution_time, None
        
        # Docker is available, proceed with container execution
        container_name = f"{settings.DOCKER_CONTAINER_PREFIX}{uuid.uuid4().hex}"
        
        # Create and start container with optimized settings
        container = client.containers.run(
            image=settings.DOCKER_IMAGE_NAME,
            name=container_name,
            command="sh",
            detach=True,
            volumes={
                code_dir: {'bind': '/code/temp', 'mode': 'rw'}
            },
            mem_limit='512m',  # Increased memory limit
            nano_cpus=4000000000,  # 4 CPU cores
            network_disabled=True,  # Disable network
            environment={
                'JAVA_OPTS': '-server -Xms32m -Xmx256m -XX:+UseParallelGC -XX:+OptimizeStringConcat -XX:+UseStringDeduplication',
                'PYTHONUNBUFFERED': '1',
                'PYTHONOPTIMIZE': '2',  # Enable Python optimizations
                'PYTHONDONTWRITEBYTECODE': '1'  # Disable .pyc files
            }
        )
        
        # Execute code based on language
        if language == 'python':
            exec_command = "/code/exec_scripts/python_exec.sh"
        elif language == 'java':
            exec_command = "/code/exec_scripts/java_exec.sh"
        
        # Execute the code with timeout
        start_time = time.time()
        try:
            exec_result = container.exec_run(
                exec_command,
                timeout=20  # Increased timeout
            )
            
            # Read output file
            if language == 'python':
                output_path = os.path.join(code_dir, 'output.txt')
            elif language == 'java':
                # Check if compilation was successful
                compile_output_path = os.path.join(code_dir, 'compile_output.txt')
                if os.path.exists(compile_output_path):
                    with open(compile_output_path, 'r') as f:
                        compile_output = f.read().strip()
                    if compile_output:
                        return 'error', compile_output, time.time() - start_time, container_name
                
                output_path = os.path.join(code_dir, 'output.txt')
            
            if os.path.exists(output_path):
                with open(output_path, 'r') as f:
                    output = f.read()
            else:
                output = "No output generated"
            
            status = 'completed'
            
        except Exception as e:
            output = f"Error executing code: {str(e)}"
            status = 'error'
        
        execution_time = time.time() - start_time
        
        # Cleanup the container
        container.remove(force=True)
        
        return status, output, execution_time, container_name
    
    except Exception as e:
        return 'error', str(e), 0, None
    finally:
        # Clean up the temp directory
        if 'code_dir' in locals() and os.path.exists(code_dir):
            shutil.rmtree(code_dir)

def build_docker_image():
    """Build the Docker image for code execution"""
    if not DOCKER_AVAILABLE:
        print("Docker is not available. Skipping image build.")
        return False
        
    try:
        client.images.build(
            path=str(settings.BASE_DIR),
            tag=settings.DOCKER_IMAGE_NAME,
            rm=True
        )
        return True
    except Exception as e:
        print(f"Error building Docker image: {e}")
        return False

def cleanup_containers():
    """Clean up all containers created by the system"""
    if not DOCKER_AVAILABLE:
        return
        
    containers = client.containers.list(
        all=True,
        filters={'name': settings.DOCKER_CONTAINER_PREFIX}
    )
    for container in containers:
        try:
            container.remove(force=True)
        except Exception as e:
            print(f"Error removing container {container.name}: {e}")

def initialize_docker():
    """Initialize Docker environment"""
    # Ensure temp directory exists
    os.makedirs(settings.TEMP_CODE_DIR, exist_ok=True)
    
    if not DOCKER_AVAILABLE:
        print("Docker is not available. Running in development mode.")
        return
    
    # Clean up any existing containers
    cleanup_containers()
    
    # Build Docker image
    build_docker_image() 