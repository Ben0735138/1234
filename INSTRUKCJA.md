# Instrukcja Budowania Pliku `.exe`

Aby przekształcić aplikację Python w samodzielny plik wykonywalny `.exe` dla systemu Windows, postępuj zgodnie z poniższymi krokami.

## Wymagania

- Zainstalowany Python 3.x w systemie.
- Dostęp do wiersza poleceń (Command Prompt lub PowerShell).

## Krok 1: Przygotowanie środowiska

1.  **Umieść pliki w jednym folderze.**
    Upewnij się, że pliki `shortcut_manager.py` oraz `shortcuts.json` znajdują się w tym samym folderze.

2.  **Otwórz wiersz poleceń.**
    Przejdź do folderu, w którym umieściłeś pliki. Możesz to zrobić, wpisując `cd` w wierszu poleceń, a następnie ścieżkę do folderu, np.:
    ```bash
    cd C:\Sciezka\Do\Twojego\Folderu
    ```

## Krok 2: Instalacja zależności

Jeśli jeszcze tego nie zrobiłeś, musisz zainstalować wymagane biblioteki. Wpisz w wierszu poleceń:

```bash
pip install keyboard pyinstaller
```

-   `keyboard` jest potrzebny do działania aplikacji.
-   `pyinstaller` to narzędzie, którego użyjemy do stworzenia pliku `.exe`.

## Krok 3: Budowanie pliku `.exe`

Teraz możesz użyć `pyinstaller` do spakowania aplikacji. Wpisz w wierszu poleceń następującą komendę:

```bash
pyinstaller --onefile --windowed --add-data "shortcuts.json;." shortcut_manager.py
```

### Wyjaśnienie opcji:

-   `--onefile`: Tworzy jeden, samodzielny plik `.exe`, zamiast folderu z wieloma plikami.
-   `--windowed`: Zapobiega pojawianiu się czarnego okna konsoli w tle podczas uruchamiania aplikacji z interfejsem graficznym.
-   `--add-data "shortcuts.json;."`: Ta kluczowa opcja dołącza plik `shortcuts.json` do pliku wykonywalnego. Dzięki temu aplikacja będzie miała dostęp do domyślnej konfiguracji, nawet gdy zostanie uruchomiona w innym miejscu. Kropka (`.`) oznacza, że plik wewnątrz `.exe` będzie znajdował się w głównym folderze aplikacji.

## Krok 4: Znalezienie gotowego pliku

Po zakończeniu procesu `pyinstaller` utworzy kilka folderów. Twój gotowy plik `.exe` będzie znajdował się w folderze o nazwie `dist`.

Możesz teraz skopiować plik `shortcut_manager.exe` z folderu `dist` w dowolne miejsce i uruchomić go. Aplikacja powinna działać bez potrzeby instalowania Pythona czy dodatkowych bibliotek na docelowym komputerze.
