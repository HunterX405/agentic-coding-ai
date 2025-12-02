import os
from google.genai import types


def get_files_info(directory="."):

    if directory.startswith('..') or directory.startswith('/'):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    
    # The working directory is handled by the API itself.
    # The path should be relative to the working directory.
    if not os.path.isdir(directory):
        return f'Error: "{directory}" is not a directory'

    dir_path = directory
    result = f'\n{dir_path}\n'
    for file_path in os.scandir(dir_path):
        result += f"- {file_path.name}: file_size={file_path.stat().st_size} bytes, is_dir={file_path.is_dir()}\n"

    return result


schema_get_files_info = {
    "name": "get_files_info",
    "description": "Lists files in the specified directory along with their sizes, constrained to the working directory.",
    "parameters": {
        "type": "object",
        "properties": {
            "directory": {
                "type": "string",
                "description": "The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            },
        },
        "required": [], # directory is not required, as per the description.
    },
}