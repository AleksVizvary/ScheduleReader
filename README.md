# ScheduleReader

I made this because manually copying my work schedule from Excel into a calendar was annoying.

The program reads an `.xlsx` work schedule, finds shifts for a selected person and generates an `.ics` calendar file ready to import.

## what it does

- reads Excel schedules with openpyxl
- finds shifts for selected employees
- creates calendar events with `icalendar`
- exports a ready `.ics` file
- works with the same schedule format I use at work

## setup

```bash
git clone https://github.com/AleksVizvary/ScheduleReader.git
cd ScheduleReader
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Employee names are read from the schedule's `Name` sections, ending at `Total Paid`. Provide a local `.xlsx` schedule in that format.

Place the schedule in the project folder or `DataHolder`. If there is one `.xlsx` file, it is selected automatically. If there are several, choose one from the terminal list. The generated filename uses the Polish month name found in the active worksheet, in lowercase.

## status

this is a real utility I made for myself and people I work with. I’m also working on a SwiftUI version of it in `ScheduleReader-App`.
