from parsing_xlsx import *
from setting_calendar import *
from saving_file import *
from pathlib import Path
from schedule_file import select_schedule_file
# from open_file import *

event_name = "Praca"
adress = "Kraków, Polska"

ROOT = Path(__file__).resolve().parent.parent

def main(i, path=None, boss_name=None, highlight_text='ZMIANA Z G', nicknames=None, selected_people=None):
    if path is None:
        try:
            path = select_schedule_file(ROOT)
        except (FileNotFoundError, ValueError) as error:
            print(error)
            return False
    path = Path(path)

    if not Path(path).exists():
        print(f"Brak pliku grafiku: {path}")
        return False

    month = find_month(path)
    schedule_xslx = load_schedule(path)
    employee_list = find_employees(schedule_xslx)
    if not employee_list:
        raise ValueError('Nie znaleziono pracowników w grafiku')
    client = employee_list[i]
    schedule_list = parse_schedule_to_dict(schedule_xslx, employee_list)

    cal = add_days_to_cal(schedule_list, boss_name, client, adress, event_name, highlight_text, nicknames, selected_people)
    save_file(cal, client, month)
    return True

if __name__ == "__main__":
    main(1)
