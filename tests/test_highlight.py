import sys
import unittest
from datetime import datetime, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'program'))

from setting_calendar import add_days_to_cal, create_description


class HighlightTests(unittest.TestCase):
    def setUp(self):
        self.day = {
            'Aleks': [time(9), time(17)],
            'Gosia': [time(9), time(15)],
            'Ola': 'wolne',
        }

    def test_existing_default_message(self):
        _, description = create_description(self.day, 'Aleks', 'Gosia')
        self.assertTrue(description.startswith('\tZMIANA Z G\n'))

    def test_custom_text_and_person_placeholder_in_calendar(self):
        calendar = add_days_to_cal(
            {datetime(2027, 1, 2): self.day}, 'Gosia', 'Aleks', '', 'Praca',
            'Zmiana z {osoba}!',
        )
        event = next(item for item in calendar.walk() if item.name == 'VEVENT')
        self.assertTrue(str(event['description']).startswith('\tZmiana z Gosia!\n'))

    def test_highlighted_person_absent(self):
        _, description = create_description(self.day, 'Aleks', 'Ola', 'Wyróżniona osoba')
        self.assertNotIn('Wyróżniona osoba', description)

    def test_nicknames_apply_only_to_highlight(self):
        _, description = create_description(
            self.day, 'Aleks', 'Gosia', 'Zmiana z {osoba}', {'Gosia': 'G', 'Ola': 'O'},
        )
        self.assertIn('Zmiana z G\n', description)
        self.assertIn('Gosia: 9-15', description)
        self.assertIn('Ola: wolne', description)
        self.assertNotIn('\nG: ', description)
        self.assertNotIn('\nO: ', description)

    def test_first_names_and_nicknames_are_used_in_their_respective_lines(self):
        day = {'Ala Nowak': [time(8), time(16)], 'Gosia Kowalska': [time(9), time(17)],
               'Ola Lis': [time(12), time(18)], 'Jan Kowal': 'wolne'}
        _, description = create_description(day, 'Ala Nowak', None,
                                            nicknames={'Gosia Kowalska': 'G', 'Ola Lis': 'O', 'Jan Kowal': 'J'},
                                            selected_people=['Gosia Kowalska', 'Ola Lis', 'Jan Kowal'],
                                            date=datetime(2027, 1, 2))
        self.assertEqual(description, 'OTWARCIE Z G\n4h z O\nGosia: 9-17\nOla: 12-18\nJan: wolne\n')

    def test_highlight_without_nickname_uses_first_name(self):
        day = {'Ala Nowak': [time(8), time(16)], 'Gosia Kowalska': [time(9), time(17)]}
        _, description = create_description(day, 'Ala Nowak', None,
                                            selected_people=['Gosia Kowalska'], date=datetime(2027, 1, 2))
        self.assertEqual(description, 'OTWARCIE Z Gosia\nGosia: 9-17\n')

    def test_selected_person_has_day_off(self):
        self.assertEqual(create_description(self.day, 'Ola', 'Gosia', 'Tekst'), (None, None))

    def test_opening_combinations(self):
        for first, second, opening in [(8, 8, True), (8, 9, True), (9, 8, True), (9, 9, False)]:
            with self.subTest(first=first, second=second):
                day = {'Aleks': [time(first), time(16)], 'Gosia': [time(second), time(17)]}
                _, description = create_description(day, 'Aleks', None, nicknames={'Gosia': 'G'},
                                                    selected_people=['Gosia'], date=datetime(2027, 1, 4))
                self.assertEqual('OTWARCIE Z G' in description, opening)
                if opening:
                    self.assertNotIn('h z G', description)

    def test_closing_weekday_and_sunday(self):
        for date, hour in [(datetime(2027, 1, 4), 22), (datetime(2027, 1, 3), 21)]:
            with self.subTest(date=date):
                day = {'Aleks': [time(14), time(hour)], 'Gosia': [time(15), time(hour)]}
                _, description = create_description(day, 'Aleks', None, nicknames={'Gosia': 'G'},
                                                    selected_people=['Gosia'], date=date)
                self.assertIn('ZAMKNIĘCIE Z G', description)
                self.assertNotIn('h z G', description)

    def test_selected_multiple_people_and_overlap(self):
        day = {'Aleks': [time(12), time(20)], 'Gosia': [time(17), time(22)],
               'Ola': [time(11), time(15)], 'Jan': [time(20), time(22)]}
        calendar = add_days_to_cal({datetime(2027, 1, 4): day}, None, 'Aleks', '', 'Praca',
                                   nicknames={'Gosia': 'G', 'Ola': 'O'},
                                   selected_people=['Gosia', 'Ola', 'Jan'])
        event = next(item for item in calendar.walk() if item.name == 'VEVENT')
        description = str(event['description'])
        self.assertIn('3h z G\n', description)
        self.assertIn('3h z O\n', description)
        self.assertNotIn('0h z Jan', description)
        self.assertIn('Jan: 20-22', description)

    def test_only_selected_person_is_highlighted(self):
        day = {'Aleks': [time(8), time(16)], 'Gosia': [time(9), time(17)],
               'Ola': [time(8), time(16)]}
        _, description = create_description(day, 'Aleks', None, selected_people=['Gosia'],
                                            date=datetime(2027, 1, 4))
        self.assertIn('OTWARCIE Z Gosia', description)
        self.assertNotIn('OTWARCIE Z Ola', description)
        self.assertIn('Ola: 8-16', description)


if __name__ == '__main__':
    unittest.main()
