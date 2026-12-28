import os
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from openpyxl import Workbook
from icalendar import Calendar

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'program'))

import main
import run_main
from schedule_file import select_schedule_file
from parsing_xlsx import find_month


class ScheduleFileTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)

    def test_single_file_is_selected_without_input(self):
        path = self.root / '01. STYCZEN 2027.xlsx'
        path.touch()
        (self.root / '~$temporary.xlsx').touch()
        with patch('builtins.input', side_effect=AssertionError('unexpected prompt')):
            self.assertEqual(select_schedule_file(self.root), path)

    def test_file_in_dataholder_is_found(self):
        folder = self.root / 'DataHolder'
        folder.mkdir()
        path = folder / 'plan.XLSX'
        path.touch()
        self.assertEqual(select_schedule_file(self.root), path)

    def test_no_file_reports_error(self):
        with self.assertRaisesRegex(FileNotFoundError, 'Nie znaleziono pliku'):
            select_schedule_file(self.root)

    def test_multiple_files_allow_choice_after_invalid_input(self):
        (self.root / 'a.xlsx').touch()
        selected = self.root / 'b.xlsx'
        selected.touch()
        with patch('builtins.input', side_effect=['0', 'foo', '2']):
            self.assertEqual(select_schedule_file(self.root), selected)

    def test_no_input_reports_error(self):
        (self.root / 'a.xlsx').touch()
        (self.root / 'b.xlsx').touch()
        with patch('builtins.input', side_effect=EOFError):
            with self.assertRaisesRegex(ValueError, 'Nie wybrano'):
                select_schedule_file(self.root)

    def test_both_entry_points_use_selected_filename(self):
        book = Workbook()
        sheet = book.active
        sheet.append(['Grafik STYCZEN 2027', 'header'])
        sheet.append([None, datetime(2027, 1, 2)])
        sheet.append(['Name', 'Shift'])
        sheet.append(['Ala', '9-17'])
        sheet.append(['Total Paid', None])
        path = self.root / '01. STYCZEN 2027.xlsx'
        book.save(path)
        previous_directory = os.getcwd()
        self.addCleanup(os.chdir, previous_directory)
        os.chdir(self.root)
        for module in (main, run_main):
            with self.subTest(entry_point=module.__name__):
                self.assertTrue(module.main(0, path))
                output = self.root / 'icsHolder' / 'grafik_styczen_Ala.ics'
                calendar = Calendar.from_ical(output.read_bytes())
                events = [event for event in calendar.walk() if event.name == 'VEVENT']
                self.assertEqual(len(events), 1)
                self.assertEqual(events[0].decoded('dtstart'), datetime(2027, 1, 2, 9))

    def test_all_months_in_worksheet(self):
        for month in ['STYCZEŃ', 'LUTY', 'MARZEC', 'KWIECIEŃ', 'MAJ', 'CZERWIEC',
                      'LIPIEC', 'SIERPIEŃ', 'WRZESIEŃ', 'PAŹDZIERNIK', 'LISTOPAD', 'GRUDZIEŃ']:
            with self.subTest(month=month):
                book = Workbook()
                book.active['A1'] = f'Grafik {month} 2027'
                path = self.root / 'test.xlsx'
                book.save(path)
                self.assertEqual(find_month(path), month.lower())

    def test_month_missing_or_ambiguous(self):
        book = Workbook()
        path = self.root / 'test.xlsx'
        book.active['A1'] = 'Grafik'
        book.save(path)
        with self.assertRaisesRegex(ValueError, 'Nie znaleziono nazwy miesiąca'):
            find_month(path)
        book.active['A1'] = 'styczeń i luty'
        book.save(path)
        with self.assertRaisesRegex(ValueError, 'kilka nazw miesięcy'):
            find_month(path)

    def test_full_workflow_from_file_selection_to_calendar(self):
        book = Workbook()
        sheet = book.active
        sheet.append(['GRAFIK STYCZEN 2027', None, None, None, None])
        sheet.append([None, datetime(2027, 1, 2), None, datetime(2027, 1, 3), None])
        sheet.append(['Name', 'Shift', 'Hrs', 'Shift', 'Hrs'])
        sheet.append(['Ala', '8-16', 8, '14-21', 7])
        sheet.append(['Gosia', '9-17', 8, '15-21', 6])
        sheet.append(['Ola', '12-18', 6, 'w', None])
        sheet.append(['Total Paid', None, None, None, None])
        book.save(self.root / 'arbitrary-name.xlsx')
        previous_directory = os.getcwd()
        self.addCleanup(os.chdir, previous_directory)
        os.chdir(self.root)
        with patch.object(main, 'ROOT', self.root):
            self.assertTrue(main.main(0, nicknames={'Gosia': 'G'}, selected_people=['Gosia']))
        calendar = Calendar.from_ical((self.root / 'icsHolder' / 'grafik_styczen_Ala.ics').read_bytes())
        events = {event.decoded('dtstart'): event for event in calendar.walk('VEVENT')}
        self.assertEqual(set(events), {datetime(2027, 1, 2, 8), datetime(2027, 1, 3, 14)})
        self.assertEqual(events[datetime(2027, 1, 2, 8)].decoded('dtend'), datetime(2027, 1, 2, 16))
        self.assertIn('OTWARCIE Z G', str(events[datetime(2027, 1, 2, 8)]['description']))
        self.assertIn('Ola: 12-18', str(events[datetime(2027, 1, 2, 8)]['description']))
        self.assertEqual(events[datetime(2027, 1, 3, 14)].decoded('dtend'), datetime(2027, 1, 3, 21))
        self.assertIn('ZAMKNIĘCIE Z G', str(events[datetime(2027, 1, 3, 14)]['description']))
        self.assertIn('Ola: wolne', str(events[datetime(2027, 1, 3, 14)]['description']))

    def test_batch_includes_every_employee(self):
        book = Workbook()
        sheet = book.active
        sheet.append(['GRAFIK STYCZEN 2027', None])
        sheet.append([None, datetime(2027, 1, 2)])
        sheet.append(['Name', 'Shift'])
        for index in range(8):
            sheet.append([f'Pracownik {index + 1}', '9-17'])
        sheet.append(['Total Paid', None])
        path = self.root / 'schedule.xlsx'
        book.save(path)
        previous_directory = os.getcwd()
        self.addCleanup(os.chdir, previous_directory)
        os.chdir(self.root)
        self.assertTrue(run_main.run_all(path))
        outputs = list((self.root / 'icsHolder').glob('*.ics'))
        self.assertEqual(len(outputs), 8)
        self.assertTrue((self.root / 'icsHolder' / 'grafik_styczen_Pracownik_8.ics').is_file())


if __name__ == '__main__':
    unittest.main()
