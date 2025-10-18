import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file located at the specified path within the working directory and returns its output.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "filepath": types.Schema(
                type=types.Type.STRING,
                description="The filepath of the Python file to execute, relative to the working directory. If not provided, will return error",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="A list of arguments to pass to the Python script during execution.",
            ),
        },
    ),
)


def run_python_file(working_directory, filepath, args=[]):
    working_directory = os.path.abspath(working_directory)
    full_file_path = os.path.abspath(os.path.join(working_directory, filepath))
    if not full_file_path.startswith(working_directory):
        return (
            f'Error: Cannot execute "{filepath}" as it is outside the permitted working directory'
        )
    if not os.path.exists(full_file_path):
        return f'Error: File "{filepath}" not found.'
    if not filepath.endswith(".py"):
        return f'Error: "{filepath}" is not a Python file.'
    try:

        result = subprocess.run(
            ["python", full_file_path] + args,
            timeout=30,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        ret = f"\n_________________________________\n"
        ret += f"\nSTDOUT: {str(result.stdout)}"
        ret += f"\nSTDERR: {str(result.stderr)}"
        if result.returncode != 0:
            ret += f"\nProcess exited with code {str(result.returncode)}"
        if not result.stdout:
            ret += "\nNo output produced."
        ret += f"\n_________________________________\n"
        return ret
    except Exception as e:
        return f"\nError: executing Python file: {e}"
