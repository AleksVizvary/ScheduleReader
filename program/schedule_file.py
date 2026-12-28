from pathlib import Path


def select_schedule_file(root):
    root = Path(root)
    directories = (root, root / 'DataHolder')
    files = sorted(
        (path for directory in directories if directory.is_dir()
         for path in directory.iterdir()
         if path.is_file() and path.suffix.lower() == '.xlsx'
         and not path.name.startswith('~$')),
        key=lambda path: str(path.relative_to(root)).casefold(),
    )
    if not files:
        raise FileNotFoundError('Nie znaleziono pliku .xlsx w folderze projektu ani w DataHolder')
    if len(files) == 1:
        return files[0]

    print('Wybierz plik grafiku:')
    for number, path in enumerate(files, start=1):
        print(f'{number}. {path.relative_to(root)}')
    while True:
        try:
            choice = input('Numer pliku: ').strip()
        except EOFError as error:
            raise ValueError('Nie wybrano pliku grafiku') from error
        if choice.isdecimal() and 1 <= int(choice) <= len(files):
            return files[int(choice) - 1]
        print('Podaj numer z listy.')
