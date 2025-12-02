import os, subprocess

def run_python_file(working_directory, file_path: str, args=[]):
    if file_path.startswith('..') or file_path.startswith('/'):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
    if not file_path.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file.'
    
    try:
        result: subprocess.CompletedProcess = subprocess.run(['python3',os.path.join(working_directory, file_path)]+args, timeout=30, capture_output=True, text=True)
        message = f'STDOUT:{result.stdout if result.stdout else "No output produced."}\nSTDERR:{result.stderr if result.stderr else "No error produced."}'
        if code := result.returncode:
            if result.returncode == 2:
                raise FileNotFoundError
            message += f'Process exited with code {code}'
        return message

    except FileNotFoundError:
        return f'Error: File "{file_path}" not found.'
    except Exception as e:
        return f"Error: executing Python file: {e}"
    

schema_run_python_file = {
    "name": "run_python_file",
    "description": "Runs the specified python file with the arguments, constrained to the working directory.",
    "parameters": {
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "The path of the python file from the working directory.",
            },
            "args": {
                "type": "array",
                "items": {"type": "string"},
                "description": "A list of arguments to be passed to the python file.",
            },
        },
        "required": ["file_path"],
    },
}