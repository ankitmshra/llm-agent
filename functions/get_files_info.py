import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)


def get_files_info(working_directory, directory="."):
    full_directory_path = os.path.join(working_directory, directory)
    if not full_directory_path.startswith(working_directory):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if not os.path.exists(full_directory_path):
        return f'Error: "{directory}" is not a directory'

    file_info = []
    try:
        for item in os.listdir(full_directory_path):
            item_path = os.path.join(full_directory_path, item)
            filestr = ""
            filestr = filestr + item + ": "
            filestr = filestr + "file_size=" + str(os.path.getsize(item_path)) + " bytes,"
            if os.path.isdir(item_path):
                filestr = filestr + " is_dir=True"
            else:
                filestr = filestr + " is_dir=False"
            file_info.append(filestr)
        return "\n".join(file_info)
    except Exception as e:
        return f"Error: {str(e)}"
