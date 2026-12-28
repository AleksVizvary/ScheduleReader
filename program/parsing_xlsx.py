from openpyxl import load_workbook
import re
import unicodedata
from classes import *

MONTHS = {
    'styczen', 'luty', 'marzec', 'kwiecien', 'maj', 'czerwiec',
    'lipiec', 'sierpien', 'wrzesien', 'pazdziernik', 'listopad', 'grudzien',
}


def find_month(path):
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        found = {}
        for row in workbook.active.iter_rows(values_only=True):
            for value in row:
                if not isinstance(value, str):
                    continue
                for word in re.findall(r'[^\W\d_]+', value.lower(), flags=re.UNICODE):
                    normalized = ''.join(char for char in unicodedata.normalize('NFKD', word)
                                         if not unicodedata.combining(char))
                    if normalized in MONTHS:
                        found.setdefault(normalized, word)
        if not found:
            raise ValueError('Nie znaleziono nazwy miesiąca w arkuszu grafiku')
        if len(found) > 1:
            raise ValueError('W arkuszu znaleziono kilka nazw miesięcy: ' + ', '.join(found.values()))
        return next(iter(found.values()))
    finally:
        workbook.close()

def load_schedule(path):
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        # Match the previous Excel reader, which used the first row as headers.
        return list(workbook.active.iter_rows(min_row=2, values_only=True))
    finally:
        workbook.close()


def find_employees(schedule_xslx):
    employees = []
    in_employee_block = False
    for row in schedule_xslx:
        value = row[0] if row else None
        if not isinstance(value, str):
            continue
        name = value.strip()
        if name.casefold() == 'name':
            in_employee_block = True
        elif name.casefold() == 'total paid':
            in_employee_block = False
        elif in_employee_block and name and name not in employees:
            employees.append(name)
    return employees

# We're walking columns and checking cells:
# When cell's a date we start adding data to day dict;
# After we found another date-cell, we're creating a new day dict;
def parse_schedule_to_dict(schedule_xslx, employee_list):
    schedule_list = {}
    present_day = 0

    for column in zip(*schedule_xslx):
        for value, row in zip(column, schedule_xslx):
            cell = Cell(value)
            employee = cell.what_employee(employee_list, row)
            if cell.is_time():
                schedule_list[present_day][employee] = cell.get_time()


            # Checking if cell I am in now is a date cell
            # If yes, that means a new day has started
            if cell.is_date():
                present_day = cell.date()
                schedule_list[present_day] = {f'{person}':"wolne" for person in employee_list}


    return schedule_list





