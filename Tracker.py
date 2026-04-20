import pandas as pd
from colors import *

class Tracker:
    def __init__(self, ids, id_name, *columns):
        self.ids = ids
        self.index = id_name
        
        #create empty dataframe
        df_columns = [id_name]
        for col in columns:
            df_columns.append(col)
        df = pd.DataFrame(columns = df_columns)

        #populate dataframe with IDs and empty string
        for id in ids:
            new_row = {id_name: id}
            for col in columns:
                new_row[col] = ""

            df.loc[len(df)] = new_row
        df.set_index(id_name, inplace=True)

        self.df = df

    def id_exists(self, id):
        return True if id in self.df.index else False

    def get_row(self, id):
        return self.df.loc[id]
    
    def add_empty_row(self, id):
        row = {col: "" for col in self.df.columns}
        self.df.loc[id] = row    
        
    def get_cell(self, id, col):
        if not self.id_exists(id):
            print(f"{RED} Invalid ID {RESET}{MAGENTA}{id}{RESET}")
            return None

        if not col in self.df.columns:
            print(f"{YELLOW} Column not found: {RESET}{MAGENTA}{col}{RESET}")
            col = "other"

        return self.df.loc[id, col]

    def update_cell(self, id, col, new_text):
        if not self.id_exists(id):
            self.add_empty_row(id)

        if not col in self.df.columns:
            print(f"{YELLOW} Column not found: {RESET}{MAGENTA}{col}{RESET}")
            col = "other"

        if self.df.loc[id, col] == "":
            self.df.loc[id, col] = new_text
        else:
            self.df.loc[id, col] = self.df.loc[id, col] + "; " + new_text

    def add_NA_string(self):
        self.df.replace("", "NA", inplace=True)

    def save_as_csv(self, fileName):
        self.df.to_csv(fileName, index=True)