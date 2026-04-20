import argparse
import os
from tqdm import tqdm   
from pathlib import Path
from Tracker import Tracker
from File import File
from Transcript import Transcript
from colors import *

if __name__ == "__main__":

   parser = argparse.ArgumentParser(description="Check and format files in folder based on Variage OL2 criteria, track outputs.")
   parser.add_argument("input_dir", type=str, help="Path to TF folder.")
   args = parser.parse_args()

   
   ids =[]
   with open(f"{os.path.dirname(os.path.abspath(__file__))}/ids.txt", "r", encoding="utf-8") as f:
      for line in f:
         ids.append(line.strip())
   tracker = Tracker(ids, "p_id", "txt", "mp3", "wav", "other", "warnings")

   #check folders
   base_path = args.input_dir
   print(f"{CYAN}Now working on folder {RESET}{MAGENTA}{base_path}.{RESET}")
   path_finishedFiles = base_path + "/3_finished_correcting"
   if not os.path.exists(Path(path_finishedFiles)):
      print(f"{RED}ERROR - no finishedFiles folder {RESET}{MAGENTA}{path_finishedFiles}{RESET}")
      quit() 
   path_ignoredFiles = base_path + "/4_ignore"
   if not os.path.exists(Path(path_ignoredFiles)):
      print(f"{RED}ERROR - no ignore folder {RESET}{MAGENTA}{path_ignoredFiles}{RESET}")
      quit() 
   path_correctedFiles = base_path + "/2_corrected_transcripts"
   if not os.path.exists(Path(path_correctedFiles)):
      print(f"{RED}ERROR - no corrected_transcripts folder {RESET}{MAGENTA}{path_correctedFiles}{RESET}")
      quit()
   path_formattedFiles = base_path + "/1_corrected_transcripts_formatted"
   if not os.path.exists(path_formattedFiles): 
      os.makedirs(path_formattedFiles) 

   #loop base folder
   open_files = [file for file in os.listdir(base_path) if os.path.isfile(f"{base_path}/{file}")]
   if len(open_files) > 0:
      for file in tqdm(open_files, desc=f"{CYAN}Checking base folder", unit="file"):
         current_file = File(os.fsdecode(file), base_path)
         tracker.update_cell(current_file.id, current_file.type, "open")
         if not current_file.id in ids and "unknown ID" not in tracker.get_cell(current_file.id, "warnings"):
            tracker.update_cell(current_file.id, "warnings", "unknown ID")
   else:
      print(f"{GREEN}No files in open{RESET}")

   #loop finished
   org_files = [file for file in os.listdir(path_finishedFiles) if os.path.isfile(f"{path_finishedFiles}/{file}")]
   if len(org_files) > 0:
      for file in tqdm(org_files, desc=f"{CYAN}Checking original files", unit="file"):
         current_file = File(os.fsdecode(file), path_finishedFiles)
         tracker.update_cell(current_file.id, current_file.type, "finished")
         if not current_file.id in ids and "unknown ID" not in tracker.get_cell(current_file.id, "warnings"):
            tracker.update_cell(current_file.id, "warnings", "unknown ID")
   else:
      print(f"{YELLOW}No files in finished_correcting{YELLOW}")

   #loop ignore
   ign_files = [file for file in os.listdir(path_ignoredFiles) if os.path.isfile(f"{path_ignoredFiles}/{file}")]
   if len(ign_files) > 0:
      for file in tqdm(ign_files, desc=f"{CYAN}Checking files to be ignored", unit="file"):
         current_file = File(os.fsdecode(file), path_ignoredFiles)
         tracker.update_cell(current_file.id, current_file.type, "ignored")
         if not current_file.id in ids and "unknown ID" not in tracker.get_cell(current_file.id, "warnings"):
            tracker.update_cell(current_file.id, "warnings", "unknown ID")
   else:
      print(f"{YELLOW}No files in ignore{RESET}")

   #loop corrected
   cor_files = [file for file in os.listdir(path_correctedFiles) if os.path.isfile(f"{path_correctedFiles}/{file}")]
   if len(cor_files) > 0:
      for file in tqdm(cor_files, desc=f"{CYAN}Processing and formatting corrected files", unit="file"):
         print(f"{CYAN}Formatting {RESET}{MAGENTA}{current_file.name}{RESET}.")
         current_file = Transcript(os.fsdecode(file), path_correctedFiles)
         tracker.update_cell(current_file.id, current_file.type, "corrected")
         if not current_file.id in ids and "unknown ID" not in tracker.get_cell(current_file.id, "warnings"):
            tracker.update_cell(current_file.id, "warnings", "unknown ID")

         current_file.read_content()
         current_file.format_file()
         finished_file = current_file.save_formatted_file(path_formattedFiles)
         
         warnings = Transcript.check_file(finished_file)
         tracker.update_cell(current_file.id, "warnings", warnings)

         
   else:
      print(f"{RED}No files in corrected_transcripts{RESET}")

   #save output file
   tracker.add_NA_string()
   csv_name = f"{base_path}/OL2_T{base_path.removeprefix("Time ")}_fileOverview.csv"
   tracker.save_as_csv(csv_name)
   print(f"{GREEN}Saved tracker as {RESET}{MAGENTA}{csv_name}{RESET}")
   