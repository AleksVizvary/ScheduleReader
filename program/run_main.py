from pathlib import Path

from main import ROOT, main
from parsing_xlsx import find_employees, load_schedule
from schedule_file import select_schedule_file


def run_all(path=None):
    if path is None:
        try:
            path = select_schedule_file(ROOT)
        except (FileNotFoundError, ValueError) as error:
            print(error)
            return False

    path = Path(path)
    if not path.exists():
        print(f'Brak pliku grafiku: {path}')
        return False

    employees = find_employees(load_schedule(path))
    if not employees:
        raise ValueError('Nie znaleziono pracowników w grafiku')
    for index in range(len(employees)):
        if not main(index, path):
            return False
    return True


if __name__ == '__main__':
    run_all()
