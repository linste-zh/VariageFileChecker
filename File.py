from pathlib import Path

class File:
    def __init__(self, file, folder):
        file_info = file.split("_")

        self.name = file
        self.type = Path(file).suffix.removeprefix(".")

        self.file_path = f"{folder}/{file}"
        self.id = file_info[0].strip()
        self.tf = file_info[1].removeprefix("T")

    def show_info(self):
        print(f'''
        Name: {self.name}
        Type: {self.type}
        Path: {self.file_path}
        Id: {self.id}
        TF: {self.tf}
''')