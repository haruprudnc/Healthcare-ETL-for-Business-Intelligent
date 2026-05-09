import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta

RAW_1 = "raw_datasets/healthcare_dataset.csv"
MOD_1 = "modified_datasets/mod_healthcare_dataset.csv"
CLN_1 = "clean_datasets/cln_healthcare_dataset.csv"

RAW_2 = "raw_datasets/hospital_patient_treatment_dataset.csv"
MOD_2 = "modified_datasets/mod_hospital_patient_treatment_dataset.csv"
CLN_2 = "clean_datasets/cln_hospital_patient_treatment_dataset.csv"

SAVE_FORMAT = ['Patient Name', 'Gender', 'Age', 'Doctor Name', 'Department', 'Date of Admission', 'Discharge Date', 'Hospital Stay (Days)', 'Treatment Cost']

df = pd.read_csv("raw_datasets/healthcare_dataset.csv")
print(df.info())
print(df.head())
print(df.shape)

df = pd.read_csv("raw_datasets/hospital_patient_treatment_dataset.csv")
print(df.info())
print(df.head())
print(df.shape)

def normalize_name(text):
    text = str(text)
    lower_text = text.lower()
    normal_name = lower_text.title()
    return normal_name

def round_to_2_decimal_point(f):
    return round(f, 2)

class FirstDataset():
    def __init__(self):
        self.path = RAW_1
        self.drop_cols = ['Blood Type', 'Medical Condition', 'Hospital', 'Insurance Provider', 'Room Number', 'Admission Type', 'Medication', 'Test Results']
        self.departments = ['Gastroenterology', 'Pediatrics', 'Orthopedics', 'Cardiology', 'Neurology', 'Oncology']
        self.df = self.populate_df()
        self.doctor_department = self.assign_department_to_doctor()

        self.rename = {
            'Name': 'Patient Name',
            'Doctor': 'Doctor Name',
            'Billing Amount': 'Treatment Cost'
        }
    
    def populate_df(self):
        df = pd.read_csv(self.path)
        return df
    
    def drop(self, in_df):
        df = in_df.drop(columns=self.drop_cols)
        df.to_csv(MOD_1, index = False)
        return df
    
    def formate_patient_name(self, name):
        text = str(name)
        lower_text = text.lower()
        normal_name = lower_text.title()
        return normal_name
    
    def rename_cols(self, df):
        df.rename(columns=self.rename, inplace=True)
        return df
    
    def format_doc_name(self, name):
        parts = str(name).split()
        formatted_name = f"{parts[0][0]}. {parts[-1]}"
        return formatted_name
    
    def deduct_duration(self, start_date, end_date):
        start_date_obj = datetime.strptime(start_date, "%Y-%m-%d")
        end_date_obj = datetime.strptime(end_date, "%Y-%m-%d")

        duration = end_date_obj - start_date_obj
        return duration.days
    
    def get_department(self):
        rand_int = random.randint(0, len(self.departments) - 1)
        return self.departments[rand_int]

    def assign_department_to_doctor(self):
        doctors = list(self.df['Doctor'].unique())

        doctor_department = {}
        for doc in doctors:
            doctor_department.update({doc: self.get_department()})

        return doctor_department
    
    def infer_department_from_doctor(self, doctor_name):
        return self.doctor_department.get(doctor_name, "")


    def clean_data(self):
        self.df['Name'] = self.df['Name'].apply(self.formate_patient_name)
        self.df['Department'] = self.df['Doctor'].apply(self.infer_department_from_doctor)
        self.df['Doctor'] = self.df['Doctor'].apply(self.format_doc_name)

        durations = []
        for start, end in zip(self.df['Date of Admission'], self.df['Discharge Date']):
            durations.append(self.deduct_duration(start, end))

        self.df['Hospital Stay (Days)'] = durations

        self.df['Billing Amount'] = self.df['Billing Amount'].apply(round_to_2_decimal_point)

        self.df = self.drop(self.df)
        self.df = self.rename_cols(self.df)

    def save_df(self):
        save_df = self.df[SAVE_FORMAT]
        save_df.to_csv(MOD_1, index=False)


# def get_random_date(start_year=2020, end_year=2025):
#     rand_month = random.randint(1, 12)
#     if rand_month in [1, 3, 5, 7, 8, 10, 12]:
#         rand_day = random.randint(1, 31)
#     else:
#         rand_day = random.randint(1, 30)
    
#     if rand_month == 2:
#         rand_day = random.randint(1, 28)

#     start_date = datetime(start_year, rand_month, rand_day)
    
#     days_between = random.randint(1, 100)
    
#     random_days = random.randrange(days_between)
#     return start_date.strftime('%Y-%m-%d'), (start_date + timedelta(days=random_days)).strftime('%Y-%m-%d'), random_days


class SecondDataset():
    def __init__(self):
        self.path = RAW_2
        self.drop_cols = ['Patient ID', 'Treatment Type', 'Recovery Score']
        self.df = self.populate_df(self.path)

        self.fake = Faker()

    def create_nameholder(self):
        idx = self.df.columns.get_loc('Patient ID')
        
        names = [self.fake.name() for _ in range(len(self.df))]
        
        self.df.insert(loc=idx + 1, column='Patient Name', value=names)


    def get_random_date(self, duration):
        start_year = random.randint(2020, 2025)

        rand_month = random.randint(1, 12)
        if rand_month in [1, 3, 5, 7, 8, 10, 12]:
            rand_day = random.randint(1, 31)
        else:
            rand_day = random.randint(1, 30)
        
        if rand_month == 2:
            rand_day = random.randint(1, 28)

        start_date = datetime(start_year, rand_month, rand_day)
        
        return "", "", duration
        return start_date.strftime('%Y-%m-%d'), (start_date + timedelta(days=duration)).strftime('%Y-%m-%d'), duration


    def create_date(self):
        start_dates = []
        end_dates = []
        durations = []

        for dur in self.df['Hospital Stay (Days)']:
            start, end, duration = self.get_random_date(dur)

            start_dates.append(start)
            end_dates.append(end)
            durations.append(duration)

        self.df['Date of Admission'] = start_dates
        self.df['Discharge Date'] = end_dates
        

    def format_doc_name(self, name):
        return name[4:]

    def drop(self):
        self.df = self.df.drop(columns=self.drop_cols)

    def clean_data(self):
        self.df['Doctor Name'] = self.df['Doctor Name'].apply(self.format_doc_name)
        self.create_nameholder()
        self.create_date()
        self.drop()

    def populate_df(self, path):
        df = pd.read_csv(path)
        return df
    
    def save_df(self):
        save_df = self.df[SAVE_FORMAT]
        save_df.to_csv(MOD_2, index=False)


    def get_departments(self):
        return list(self.df['Department'].unique())
    



# obj_1 = FirstDataset()
# obj_1.clean_data()
# obj_1.save_df()

# obj_2 = SecondDataset()
# obj_2.clean_data()
# obj_2.save_df()

print(" AFTER ".center(50, "="))
pd.data
df1 = pd.read_csv(MOD_1)
df2 = pd.read_csv(MOD_2)
print(df1.info())
print(df2.info())

print(df1.head())
print(df2.head())


# print(len(df1['Doctor Name'].unique()))
