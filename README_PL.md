# Undercover Agent — jedna aplikacja Android

Ten projekt łączy interfejs Undercover Agent V5.3 (WebView) oraz Browser Bridge (Kotlin Accessibility Service + lokalny WebSocket) w jednym APK.

## Co jest zintegrowane
- Jeden ekran aplikacji uruchamia panel Undercover Agent z `assets/undercover_agent.html`.
- Browser Bridge działa w tym samym pakiecie APK; nie wymaga osobnej instalacji.
- Token WebSocket jest przekazywany bezpośrednio z warstwy natywnej; nie jest wyświetlany ani zapisywany w localStorage.
- Użytkownik jednorazowo włącza usługę dostępności Androida, a potem może używać START / PAUZA / STOP w panelu.
- Bridge zachowuje allowlistę przeglądarek, wyklucza pola haseł, sprawdza aktualny snapshot i wymaga `approved=true` dla CLICK/SET_TEXT.
- Aplikacja nie wysyła formularzy ani ankiet.

## Budowanie APK
Projekt używa JDK 17, Android SDK 35 i Gradle 8.9. Można uruchomić workflow GitHub Actions `Build Undercover Agent APK` lub lokalnie:

```bash
gradle --no-daemon :app:assembleDebug
```

Wynik: `app/build/outputs/apk/debug/app-debug.apk`.

## Ważne ograniczenia
- Źródła zawierają zintegrowaną aplikację, ale gotowość APK wymaga udanego workflow GitHub Actions oraz testu na fizycznym telefonie. Osobny APK Browser Bridge 0.2.1 nie jest finalną aplikacją unified.
- Nie wykonano testu na fizycznym telefonie.
- Obsługa drzewa dostępności zależy od przeglądarki, strony i systemu Android.
- Supabase Auth i synchronizacja profilu/bazy odpowiedzi są kolejnym etapem integracji.
- Wielojęzyczność pl-PL / en-US z możliwością dodawania kolejnych locale jest kolejnym etapem UI; obecny panel bazowy pozostaje po polsku.


## Aktualizacja V1.1 — integracja i ponowne uruchamianie

Oryginalny silnik Undercover Agent V5.3 jest osadzony w `app/src/main/assets/undercover_agent.html`. Plik `Screen1.bky` z projektu App Inventor jest pusty celowo — interfejs i logika działają w WebView. Natywny Browser Bridge (Accessibility Service + lokalny WebSocket) znajduje się w tym samym APK.

Po START aplikacja unieważnia stary snapshot i pobiera świeży stan aktualnie otwartej strony, dzięki czemu wznowienie sesji na tej samej stronie nie czeka na kolejną zmianę treści. STOP unieważnia poprzedni snapshot, aby nie można było wykonać starej akcji.

Projekt ma jeden workflow budujący zintegrowany APK. Build i test na fizycznym urządzeniu nadal są wymagane.


## Usprawnienia jakości i bezpieczeństwa — V1.3
- Automatyczne wypełnianie jest domyślnie wyłączone.
- Usunięto z interfejsu niezaimplementowane ustawienia (automatyczna nawigacja, pomijanie, uczenie poprawek i średnia pewność).
- Token parowania nie jest pokazywany ani przechowywany w localStorage.
- Rozpoznawanie nie wybiera już dowolnego najdłuższego tekstu strony jako pytania; wymaga widocznego znaku zapytania.
- Dodano ręczne zakończenie sesji, które wysyła STOP do usługi natywnej.
- Utrata połączenia WebSocket powoduje awaryjne zatrzymanie usługi.

## Zgoda na sesję — V1.2
Przed rozpoczęciem każdej nowej sesji aplikacja pokazuje natywne okno zgody. Wyjaśnia ono, że agent odczytuje widoczne pytania i może uzupełniać pola na podstawie profilu oraz zatwierdzonej bazy, ale nie wysyła ankiet i nie omija zabezpieczeń. Sesję można natychmiast zatrzymać przyciskiem STOP.


## V1.3.3 — kolejka pytań do sprawdzenia
- Pytania bez pewnego dopasowania trafiają do lokalnej kolejki „Do sprawdzenia”.
- Użytkownik sam wpisuje prawdziwą odpowiedź i zatwierdza ją przed dodaniem do bazy.
- Można usunąć pytanie bez zapisywania odpowiedzi.
- Zatwierdzenie odpowiedzi nie wykonuje żadnej akcji w przeglądarce.
- Profil, zatwierdzone odpowiedzi, kolejka pytań i ustawienia są przechowywane jako zaszyfrowany pakiet AES-GCM; klucz jest generowany i przechowywany w Android Keystore. Ochrona wymaga potwierdzenia na urządzeniu w teście instalacyjnym.


## V1.3.4 — ochrona przed utratą danych przy błędzie magazynu

- Odczyt magazynu zwraca jawny stan `empty`, `ok` albo `error`; błąd odszyfrowania nie jest traktowany jak pusty profil.
- Przy istniejącym zaszyfrowanym pakiecie odczyt nie generuje automatycznie nowego klucza. Brak lub unieważnienie klucza jest zgłaszane jako błąd, bez nadpisywania danych.
- Migracja z `localStorage` jest blokowana, gdy natywny magazyn zgłasza błąd lub jest niedostępny.
- Stare klucze `localStorage` są usuwane wyłącznie po potwierdzonym zapisie natywnym.
- Błąd zapisu jest widoczny w interfejsie; agent nie rozpocznie sesji, jeśli nie może potwierdzić zapisu.
- Wersja aplikacji: 1.0.6, versionCode 7.
- Nadal wymagane: kompilacja CI i testy na fizycznym Androidzie, w tym testy odtworzenia błędu klucza/magazynu.


## Dodatkowe utwardzenie jakości — 27.12.2026
- Historia sesji rejestruje typ zdarzenia i czas, bez kopiowania treści pytań, odpowiedzi ani zawartości stron; limit wynosi 200 zdarzeń na sesję.
- START jest blokowany, jeśli szyfrowany magazyn, usługa dostępności, połączenie Bridge lub zapis stanu sesji nie są gotowe.
- Interfejs odczytuje potwierdzenia CONTROL_STATE z natywnej usługi, zamiast zakładać, że kliknięcie przycisku oznacza wykonanie polecenia.
- Natywny WebSocket dopuszcza tylko jedno aktywne połączenie UI. Zastąpiony klient jest zamykany i nie może wydawać poleceń; utrata aktywnego klienta wymusza STOP.
- CI uruchamia testy regresyjne historii sesji i warunków START oraz sprawdza własność aktywnego połączenia Bridge.

Testy CI nie zastępują instalacji i testów na fizycznym telefonie. Nie deklarujemy kompatybilności z każdą przeglądarką ani gotowości do publikacji w Google Play, dopóki nie przejdą testy urządzeniowe i przegląd wymagań AccessibilityService.
