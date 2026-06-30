import os
import subprocess
from google.genai import types


def run_python_file(working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    
    try:
        working_dir_abs = os.path.abspath(working_directory)
        file_path_abs = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_dir = os.path.commonpath([working_dir_abs, file_path_abs]) == working_dir_abs
            
        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(file_path_abs):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not file_path_abs.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", file_path_abs]
        if args is not None:
            command.extend(args)

        result = subprocess.run(command, cwd=working_dir_abs, capture_output = True, text = True, timeout = 30)
       
        output = []

        if result.returncode != 0:
            output.append('Error: Process exited with code '+ result.returncode)

        if not result.stdout and not result.stderr:
            output.append('No output produced')  

        if result.stdout:
            output.append('STDOUT: '+ result.stdout)  

        if result.stderr:
            output.append('STDERR: '+ result.stderr)  

        return "\n".join(output)


    except Exception as e:
        return f"Error: executing Python file: {e}"
    


schema_run_python_file = types.FunctionDeclaration(
        name="run_python_file",
        description="Run a python file",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "file_path": types.Schema(
                    type=types.Type.STRING,
                    description="Path to the file, relative to the working directory",
                ),
                "args": types.Schema(
                    type=types.Type.ARRAY,
                    items=types.Schema(type=types.Type.STRING),
                    description="a list of arguments that are optional command-line arguments to pass to the Python script",
                    ),
                },
            required=["file_path"],
            ),
        )