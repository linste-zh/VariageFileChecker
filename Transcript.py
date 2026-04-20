import re
from File import File

class Transcript(File):
    def __init__(self, folder, file):
       super().__init__(folder, file)
       self.content = ""
       self.formatted = ""

    def read_content(self):
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                #skip header row
                f.readline()
                content = f.read().replace('\n', ' ')
        except UnicodeDecodeError:
            with open(self.file_path, "r", encoding="ansi") as f:
                f.readline()
                content = f.read().replace('\n', ' ')
        self.content = content
        return self.content

    def format_file(self):
        format = self.content
        if format == "": return False

        while True:
            n = 0

            #common wrong symbols
            format = format.replace("…", "...")
            format = format.replace("–", "-")

            #faulty space before dash(es)
            format, y = re.subn(r'(\w)\s+(?=--?)', r'\1', format) #remove space before "-(-)"
            n += y

            #fix common marking order issues
            format, x = re.subn(r'!--', '--!', format)  
            format, y = re.subn(r'!-', "-!", format)
            format, z = re.subn(r'\?!', "!\?", format)
            n = n + x + y + z

            #missing space around ellipses or wrong ellipses, wrong dash
            format, x = re.subn(r'(?<!\s)(?<=\S)(\.\.\.)', r' \1', format)
            format, y = re.subn(r'(\.\.\.)(?=[^\s])', r'\1 ', format)
            format = format.replace(" .. ", " ... ")
            n += x

            #missing commas around ehm, faulty commas around ehm 
            format, x = re.subn(r'(\w[-!;]?)\s*(?i:ehm)\s*(?=\w)', r'\1, ehm, ', format)
            format, y = re.subn(r',\s*(?i:ehm)\s*,(?=\s*(?:\?|\.{1,3}))', r', ehm', format)
            format, z = re.subn(r'(\.{3}|\?|\.)\s*,\s*(?i:ehm)', r'\1 ehm', format)
            n = n + x + y + z

            #remove comma after "-" except if followed by "ehm"
            format, x = re.subn(r"([A-Za-z]+-(-?)), (?!ehm\b)", r"\1\2 ", format)
            n += x

            #hypen on ehm moved to previous
            format, x = re.subn(r'(\w),\s*ehm-,', r'\1-, ehm,', format)
            n += x

            #capitalise after . and ?
            format, x = re.subn(r'(?<!\.)[.?]\s+([a-z])',
                lambda m: m.group(0)[:-1] + m.group(1).upper(),
                format)
            n += x

            #remove tripple dashes and double everything else
            format = format.replace("---", "--")
            format = format.replace("  ", " ")
            format = format.replace("??", "?")
            format = format.replace("!!", "!")
            format = format.replace(",,", ",")
            format = format.replace(";;", ";")
            print(f"clean, {n}")
            
            if n == 0:
                break

        self.formatted = format
        return self.formatted
    
    def save_formatted_file(self, output_folder):
        output_file_path = f"{output_folder}/{self.id}_T{self.tf}_OL2_formatted.txt"

        with open(output_file_path, "w", encoding="utf-8") as f:
            f.write(f"[{self.id}, session {self.tf}]\n")
            f.write(self.formatted)

        return output_file_path
         
    def check_file(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            f.readline()
            content = f.read()

        warnings = ""
        if len(re.findall(r'\sehm', content)) < 3:
            warnings = warnings + "few or no ehms; "

        if len(re.findall(r'[A-Za-z]+-(?:\s|\.|\?|-)', content)) + len(re.findall("--", content)) < 3:
            warnings = warnings + "few or no dashes; "

        if len(content) < 250:
            warnings = warnings + "very short"

        warnings = warnings.removesuffix("; ")
        return warnings
