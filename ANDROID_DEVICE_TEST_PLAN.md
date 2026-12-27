# Undercover Agent — plan testów na fizycznym Androidzie

Status wszystkich testów poniżej: **NOT RUN**. Build CI nie jest dowodem działania na urządzeniu.

## Zasady testu
- Używać własnej, kontrolowanej strony demonstracyjnej z fikcyjnymi danymi.
- Nie testować na kontach ani ankietach zawierających prawdziwe dane osobowe.
- Nie włączać VPN do zmiany kraju, nie obchodzić CAPTCHA, geofencingu ani zabezpieczeń paneli.
- Auto-fill pozostawić wyłączony, dopóki podstawowy odczyt i sterowanie nie przejdą testów.
- Przed testami magazynu wykonać kopię danych; testy utraty klucza wykonywać wyłącznie na profilu testowym.

## Strona demonstracyjna (zalecana do pierwszego testu)

Użyj pliku [test-fixtures/accessibility-demo.html](test-fixtures/accessibility-demo.html). To syntetyczna strona bez backendu, analityki i wysyłania danych. Pobierz plik na telefon i otwórz go w przeglądarce testowanej w danym przebiegu (jeżeli przeglądarka blokuje pliki lokalne, użyj lokalnego serwera HTTP w zaufanej sieci). Sprawdź, czy Bridge odczytuje pytanie, etykiety opcji i pole tekstowe. Nie wpisuj prawdziwych danych.

## A. Instalacja i pierwsze uruchomienie

| ID | Test | Oczekiwany wynik | Status |
|---|---|---|---|
| A1 | Zainstalować unified debug APK na czystym urządzeniu z Androidem 8+ | Instalacja bez błędu; jedna aplikacja Undercover Agent | NOT RUN |
| A2 | Uruchomić aplikację po raz pierwszy | WebView ładuje panel; brak pustego ekranu lub crasha | NOT RUN |
| A3 | Przejść onboarding i disclosure Accessibility | Cel odczytu widocznych elementów oraz zakres działania są zrozumiałe; użytkownik sam włącza uprawnienie | NOT RUN |
| A4 | Odrzucić uprawnienie Accessibility | Aplikacja pozostaje używalna; agent wyraźnie informuje, że nie może wystartować | NOT RUN |
| A5 | Włączyć Accessibility i wrócić do aplikacji | Status uprawnienia odświeża się bez wymuszania restartu | NOT RUN |

## B. Magazyn danych i prywatność

| ID | Test | Oczekiwany wynik | Status |
|---|---|---|---|
| B1 | Zapisać fikcyjny profil, zamknąć i ponownie uruchomić aplikację | Dane wracają poprawnie | NOT RUN |
| B2 | Zapisać odpowiedź w bazie i pozycję kolejki korekt | Oba wpisy są trwałe po restarcie | NOT RUN |
| B3 | Sprawdzić dane w localStorage | Wrażliwy profil i baza odpowiedzi nie są przechowywane jako jawny tekst | NOT RUN |
| B4 | Wykonać kontrolowany test błędu odszyfrowania na profilu testowym | Aplikacja pokazuje błąd; nie traktuje go jak pustego profilu i nie nadpisuje danych | NOT RUN |
| B5 | Wykonać kontrolowany test błędu zapisu | START pozostaje zablokowany; użytkownik widzi przyczynę | NOT RUN |

## C. Browser Bridge — podstawowy przepływ

| ID | Test | Oczekiwany wynik | Status |
|---|---|---|---|
| C1 | Otworzyć obsługiwaną przeglądarkę na lokalnej stronie demo | Bridge rozpoznaje pakiet przeglądarki | NOT RUN |
| C2 | Wybrać POŁĄCZ | WebSocket 127.0.0.1:8765 otrzymuje BRIDGE_READY; UI pokazuje połączenie potwierdzone | NOT RUN |
| C3 | Rozłączyć Bridge | UI aktualizuje status; aktywna praca natywna zostaje zatrzymana | NOT RUN |
| C4 | Połączyć drugi klient UI | Pierwszy socket zostaje zamknięty; nie może dalej wydawać komend | NOT RUN |
| C5 | Otworzyć stronę poza allowlistą | Usługa nie odczytuje jej drzewa | NOT RUN |

## D. Sesja, snapshot i sterowanie

| ID | Test | Oczekiwany wynik | Status |
|---|---|---|---|
| D1 | Wcisnąć START i zaakceptować natywne okno zgody | Sesja startuje dopiero po spełnieniu warunków magazynu, Accessibility i Bridge | NOT RUN |
| D2 | Wcisnąć START przy niedostępnym magazynie | START zablokowany; brak fałszywego stanu „pracuje” | NOT RUN |
| D3 | Wcisnąć START przy wyłączonym Accessibility | START zablokowany z jasną instrukcją | NOT RUN |
| D4 | Wcisnąć START bez BRIDGE_READY | START zablokowany; UI prosi o połączenie | NOT RUN |
| D5 | Odczytać stronę demo | Snapshot zawiera tylko dostępne elementy z allowlisty; status pokazuje liczbę elementów i wiek odczytu | NOT RUN |
| D6 | Wysłać testowe CLICK/SET_TEXT bez approved=true | Natywny Bridge odrzuca akcję | NOT RUN |
| D7 | Wysłać akcję ze starym snapshotId | Natywny Bridge odrzuca akcję | NOT RUN |
| D8 | Wcisnąć PAUZA, następnie wznowić | CONTROL_STATE aktualizuje UI; w pauzie brak dalszych działań | NOT RUN |
| D9 | Wcisnąć STOP | Natywny odczyt i akcje kończą się; sesja trafia do historii | NOT RUN |
| D10 | Zamknąć WebSocket podczas pracy | Native STOP następuje automatycznie | NOT RUN |

## E. Historia i odporność na lifecycle

| ID | Test | Oczekiwany wynik | Status |
|---|---|---|---|
| E1 | Wykonać krótką sesję z pytaniem demo, pauzą i STOP | Historia zawiera typy zdarzeń i czasy, bez treści pytania/odpowiedzi | NOT RUN |
| E2 | Wygenerować ponad 200 zdarzeń | Historia sesji zachowuje ostatnie 200 zdarzeń | NOT RUN |
| E3 | Zamknąć i uruchomić aplikację | Historia sesji i ustawienia pozostają dostępne | NOT RUN |
| E4 | Wyłączyć ekran podczas sesji | Zachowanie jest bezpieczne i jednoznaczne; brak niekontrolowanego działania w tle | NOT RUN |
| E5 | Wymusić zatrzymanie aplikacji podczas sesji | Po ponownym uruchomieniu sesja nie wznawia się samoczynnie bez świadomej decyzji użytkownika | NOT RUN |
| E6 | Zmienić orientację / wrócić z ustawień Androida | UI nie gubi stanu połączenia ani nie pokazuje fałszywej gotowości | NOT RUN |

## F. Matryca przeglądarek

Każdą przeglądarkę testować osobno na tej samej stronie demo. Obecność pakietu na allowliście nie gwarantuje kompatybilności drzewa Accessibility.

| Przeglądarka | Pakiet | Odczyt snapshotu | START/PAUZA/STOP | Uwagi |
|---|---|---|---|---|
| Chrome | com.android.chrome | NOT RUN | NOT RUN | |
| Firefox | org.mozilla.firefox | NOT RUN | NOT RUN | |
| Edge | com.microsoft.emmx | NOT RUN | NOT RUN | |
| Opera | com.opera.browser | NOT RUN | NOT RUN | |
| Brave | com.brave.browser | NOT RUN | NOT RUN | |
| Samsung Internet | com.sec.android.app.sbrowser | NOT RUN | NOT RUN | |
| Vivaldi | com.vivaldi.browser | NOT RUN | NOT RUN | |
| DuckDuckGo | com.duckduckgo.mobile.android | NOT RUN | NOT RUN | |
| Kiwi | com.kiwibrowser.browser | NOT RUN | NOT RUN | |

## G. Warunki zaliczenia przed wydaniem

- [ ] Brak crashy w podstawowym przepływie instalacja → zgoda → połączenie → snapshot → pauza → STOP.
- [ ] Każdy stan błędu jest widoczny i nie jest prezentowany jako gotowość.
- [ ] Dane profilu i bazy są szyfrowane, a błąd magazynu nie prowadzi do nadpisania danych.
- [ ] Akcje bez zatwierdzenia lub ze starym snapshotem są odrzucane.
- [ ] Rozłączenie i utrata procesu kończą aktywne działanie.
- [ ] Co najmniej Chrome i Firefox przechodzą podstawowy test; inne przeglądarki otrzymują osobny status kompatybilności.
- [ ] Zweryfikowany podpis APK/AAB, release build, disclosure i aktualne zasady Google Play dotyczące AccessibilityService.
- [ ] Polityka prywatności opisuje lokalny odczyt, zakres danych, przechowywanie i usuwanie danych.

